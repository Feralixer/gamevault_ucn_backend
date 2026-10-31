from datetime import datetime

from sqlmodel import Session, delete, select

from app.modelos.usuario import CodigoVerificacion, TokenRevocado, Usuario


class UsuarioRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        return self.sesion.get(Usuario, usuario_id)

    def obtener_por_correo(self, correo: str) -> Usuario | None:
        return self.sesion.exec(select(Usuario).where(Usuario.correo == correo)).first()

    def guardar(self, usuario: Usuario) -> Usuario:
        self.sesion.add(usuario)
        self.sesion.commit()
        self.sesion.refresh(usuario)
        return usuario


class CodigoVerificacionRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_usuario(self, usuario_id: int) -> CodigoVerificacion | None:
        consulta = select(CodigoVerificacion).where(
            CodigoVerificacion.usuario_id == usuario_id
        )
        return self.sesion.exec(consulta).first()

    def guardar(self, codigo: CodigoVerificacion) -> CodigoVerificacion:
        self.sesion.add(codigo)
        self.sesion.commit()
        self.sesion.refresh(codigo)
        return codigo

    def eliminar(self, codigo: CodigoVerificacion) -> None:
        self.sesion.delete(codigo)
        self.sesion.commit()


class TokenRevocadoRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def revocar(self, jti: str, expira_en: datetime) -> None:
        self.sesion.add(TokenRevocado(jti=jti, expira_en=expira_en))
        self.sesion.commit()

    def esta_revocado(self, jti: str) -> bool:
        return (
            self.sesion.exec(
                select(TokenRevocado).where(TokenRevocado.jti == jti)
            ).first()
            is not None
        )

    def eliminar_expirados(self, fecha_limite: datetime) -> int:
        resultado = self.sesion.exec(
            delete(TokenRevocado).where(TokenRevocado.expira_en < fecha_limite)
        )
        self.sesion.commit()
        return resultado.rowcount
