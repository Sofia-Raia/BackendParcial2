from fastapi import HTTPException, status
from app.core.security import hash_password, verify_password, create_access_token
from app.modules.usuario.unit_of_work import UsuarioUnitOfWork
from app.modules.usuario.models import Usuario
from app.modules.usuario.schemas import UsuarioRegister, UsuarioLogin
from app.modules.rol.models import UsuarioRol

class UsuarioService:
    def __init__(self, uow: UsuarioUnitOfWork) -> None:
        self.uow = uow

    def registrar_cliente(self, dto: UsuarioRegister) -> Usuario:
        """
        Registra un nuevo usuario en el sistema con la asignación automática del rol CLIENT. 
        """
        with self.uow:
            # 1. Validar unicidad del email
            if self.uow.usuarios.get_by_email(dto.email):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="El email ingresado ya se encuentra registrado."
                )
            
            # 2. Buscar el rol CLIENT obligatorio en la base de datos
            rol_client = self.uow.roles.get_by_id(1) # O buscar por código si su PK es semántica
            if not rol_client:
                # Fallback por si la PK de tu repositorio Rol es semántica ('CLIENT')
                statement = self.uow.roles.session.query(self.uow.roles.model).filter_by(codigo="CLIENT").first() 
                rol_client = statement
                
            if not rol_client:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error de configuración: El rol 'CLIENT' no está inicializado en el sistema." 
                )

            # 3. Hashear password con el framework bcrypt 
            hashed = hash_password(dto.password)

            # 4. Crear entidad de negocio
            nuevo_usuario = Usuario(
                nombre=dto.nombre,
                apellido=dto.apellido,
                email=dto.email,
                celular=dto.celular,
                password_hash=hashed
            )
            
            # Persistencia básica en el repositorio
            self.uow.usuarios.add(nuevo_usuario)
            
            # Asignación manual de la tabla intermedia física
            vinculo_rol = UsuarioRol(
                usuario_id=nuevo_usuario.id,
                rol_codigo=rol_client.codigo
            )
            self.uow.usuarios.session.add(vinculo_rol)
            self.uow.commit() # Unit of Work consolida la transacción atómica 
            
            # Cargar los roles para el mapeo del esquema de respuesta antes de cerrar
            _ = nuevo_usuario.roles
            return nuevo_usuario

    def login_usuario(self, dto: UsuarioLogin) -> str:
        """
        Verifica credenciales y genera el token de acceso JWT. 
        """
        with self.uow:
            usuario = self.uow.usuarios.get_by_email(dto.email)
            if not usuario or usuario.deleted_at is not None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Credenciales de acceso incorrectas."
                )
            
            if not verify_password(dto.password, usuario.password_hash):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Credenciales de acceso incorrectas."
                )
            
            # El subject estándar del JWT contendrá el email único 
            token_data = {"sub": usuario.email}
            return create_access_token(token_data)