from datetime import datetime

from sqlmodel import delete, select, Session, col, func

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

    def listar(
        self, busqueda: str | None, baneado: bool | None, pagina: int, limite: int
    ) -> tuple[list[Usuario], int]:
        filtros = []
        if busqueda:
            filtros.append(
                col(Usuario.nombre).ilike(f"%{busqueda}%")
                | col(Usuario.correo).ilike(f"%{busqueda}%")
            )
        if baneado is not None:
            filtros.append(Usuario.baneado == baneado)

        total = self.sesion.exec(
            select(func.count()).select_from(Usuario).where(*filtros)
        ).one()
        consulta = (
            select(Usuario)
            .where(*filtros)
            .order_by(Usuario.id)
            .offset((pagina - 1) * limite)
            .limit(limite)
        )
        return list(self.sesion.exec(consulta).all()), total

    def eliminar_no_verificados(self, creados_antes_de: datetime) -> int:
        """Borra las cuentas sin verificar creadas antes de la fecha indicada"""
        ids = select(Usuario.id).where(
            col(Usuario.verificado).is_(False),
            Usuario.fecha_creacion < creados_antes_de,
        )
        self.sesion.exec(
            delete(CodigoVerificacion).where(
                col(CodigoVerificacion.usuario_id).in_(ids)
            )
        )
        resultado = self.sesion.exec(delete(Usuario).where(col(Usuario.id).in_(ids)))
        self.sesion.commit()
        return resultado.rowcount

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
