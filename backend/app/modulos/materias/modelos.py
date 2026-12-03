from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco import ModeloBase
from app.modulos.usuarios.modelos import Usuario

RESPONSAVEL_UNICO = "uq_materias_professor_id"


class Materia(ModeloBase):
    __tablename__ = "materias"
    __table_args__ = (UniqueConstraint("professor_id", name=RESPONSAVEL_UNICO),)

    nome: Mapped[str] = mapped_column(String(150))
    descricao: Mapped[str] = mapped_column(Text)
    professor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    professor: Mapped[Usuario] = relationship(lazy="joined")
