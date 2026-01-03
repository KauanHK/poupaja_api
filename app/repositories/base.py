from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Type, Sequence, Any

from sqlalchemy import Select, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, NoResultFound
from pydantic import BaseModel

from app.db.base import Base
from app.core.exceptions import NotFound, UniqueConstraintViolation

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseDBRepository(Generic[ModelType]):
    """
    Repository base genérico com acesso direto ao banco de dados.

    Todos os repositories específicos devem herdar desta classe.
    """

    def __init__(self, db: AsyncSession, model: type[ModelType]):
        """
        Inicializa o repository.

        Args:
            db: Sessão do banco de dados.
            model: Classe do modelo SQLAlchemy.
        """

        self.db = db
        self.model = model


class BaseCreateRepository(BaseDBRepository[ModelType]):
    """
    Repository base genérico com operações de criação.

    Todos os repositories específicos devem herdar desta classe.
    """

    def __init__(self, db: AsyncSession, model: type[ModelType]):
        """
        Inicializa o repository.

        Args:
            db: Sessão do banco de dados.
            model: Classe do modelo SQLAlchemy.
        """

        self.db = db
        self.model = model

    async def create(self, obj: ModelType) -> ModelType:
        """
        Cria um novo registro no banco de dados.

        Args:
            obj: Objeto a ser criado.

        Returns:
            ModelType: Objeto criado com ID atribuído.
        """

        self.db.add(obj)

        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise UniqueConstraintViolation("Unique constraint violated") from exc

        await self.db.refresh(obj)
        return obj


class BaseRepository(BaseCreateRepository[ModelType], ABC):
    """
    Repository base genérico com operações CRUD comuns.

    Todos os repositories específicos devem herdar desta classe.
    """

    def __init__(self, db: AsyncSession, model: Type[ModelType]):
        """
        Inicializa o repository.

        Args:
            db: Sessão do banco de dados.
            model: Classe do modelo SQLAlchemy.
        """

        self.db = db
        self.model = model

    async def get_by_id(self, id: int) -> ModelType | None:
        """
        Busca um registro por ID.

        Args:
            id: ID do registro.

        Returns:
            ModelType | None: Registro encontrado ou None.
        """

        try:
            return await self.db.get_one(self.model, id)
        except NoResultFound:
            raise NotFound(f"{self.model.__name__} with id {id} not found")

    async def get_all(
        self,
        filters: BaseModel = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Sequence[ModelType]:
        """
        Retorna todos os registros com paginação opcional.

        Args:
            limit: Número máximo de registros (None = sem limite).
            offset: Número de registros a pular.

        Returns:
            Sequence[ModelType]: Lista de registros.
        """

        page = max(page, 1)
        page_size = min(max(page_size, 1), 100)

        stmt = select(self.model)
        stmt = self.get_select(stmt, filters)
        stmt = stmt.limit(page_size)
        stmt = stmt.offset((page - 1) * page_size)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_from_schema(
        self, schema: BaseModel, **extra_fields: Any
    ) -> ModelType:
        """
        Cria um registro a partir de um Pydantic schema.

        Args:
            schema: Schema Pydantic com os dados.
            **extra_fields: Campos adicionais não presentes no schema.

        Returns:
            ModelType: Objeto criado com ID atribuído.

        Example:
            ```python
            # Com apenas o schema
            user = await repo.create_from_schema(UserCreate(name="John"))

            # Com campos extras (útil para FKs, timestamps, etc)
            transaction = await repo.create_from_schema(
                TransactionCreate(amount=100),
                user_id=current_user.id,
                created_by=current_user.id
            )
            ```
        """

        data = schema.model_dump(mode="python")
        data.update(extra_fields)
        obj = self.model(**data)
        return await self.create(obj)

    async def create_many(self, objs: list[ModelType]) -> list[ModelType]:
        """
        Cria múltiplos registros de uma vez (bulk insert).

        Args:
            objs: Lista de objetos a serem criados.

        Returns:
            list[ModelType]: Lista de objetos criados.
        """

        self.db.add_all(objs)
        await self.db.commit()

        # Refresh todos os objetos
        for obj in objs:
            await self.db.refresh(obj)

        return objs

    async def create_many_from_schemas(
        self, schemas: list[BaseModel], **extra_fields: Any
    ) -> list[ModelType]:
        """
        Cria múltiplos registros a partir de Pydantic schemas (bulk insert).

        Args:
            schemas: Lista de schemas Pydantic.
            **extra_fields: Campos extras aplicados a TODOS os registros.

        Returns:
            list[ModelType]: Lista de objetos criados.

        Example:
            ```python
            categories = await repo.create_many_from_schemas(
                [
                    CategoryCreate(name="Food"),
                    CategoryCreate(name="Transport"),
                ],
                user_id=current_user.id  # Aplicado a todos
            )
            ```
        """

        objs = []
        for schema in schemas:
            data = schema.model_dump()
            data.update(extra_fields)
            objs.append(self.model(**data))

        return await self.create_many(objs)

    async def update(self, obj: ModelType) -> ModelType:
        """
        Atualiza um registro existente.

        Args:
            obj: Objeto com dados atualizados.

        Returns:
            ModelType: Objeto atualizado.
        """

        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise UniqueConstraintViolation("Unique constraint violated") from exc

        await self.db.refresh(obj)
        return obj

    async def update_from_schema(
        self,
        obj: ModelType,
        schema: BaseModel,
        exclude_unset: bool = True,
    ) -> ModelType:
        """
        Atualiza um registro a partir de um Pydantic schema.

        Args:
            obj: Objeto existente a ser atualizado.
            schema: Schema com os novos dados.
            exclude_unset: Se True, apenas campos setados são atualizados.

        Returns:
            ModelType: Objeto atualizado.

        Example:
            ```python
            user = await repo.get_by_id(1)
            updated = await repo.update_from_schema(
                user,
                UserUpdate(name="Jane")  # Apenas name é atualizado
            )
            ```
        """

        update_data = schema.model_dump(exclude_unset=exclude_unset)

        for field, value in update_data.items():
            setattr(obj, field, value)

        return await self.update(obj)

    async def delete(self, obj: ModelType) -> None:
        """
        Deleta um registro do banco de dados.

        Args:
            obj: Objeto a ser deletado.
        """

        await self.db.delete(obj)
        await self.db.commit()

    async def delete_by_id(self, id: int) -> None:
        """
        Deleta um registro por ID.

        Args:
            id: ID do registro a ser deletado.

        Raises:
            ValueError: Se o registro não for encontrado.
        """

        obj = await self.get_by_id(id)
        if obj is None:
            raise ValueError(f"{self.model.__name__} with id {id} not found")
        await self.delete(obj)

    async def exists(self, id: int) -> bool:
        """
        Verifica se um registro existe pelo ID.

        Args:
            id: ID do registro.

        Returns:
            bool: True se existe, False caso contrário.
        """

        obj = await self.get_by_id(id)
        return obj is not None

    async def count(self, filters: BaseModel | None = None) -> int:
        """
        Conta total de registros.

        Args:
            filters: Filtros opcionais.

        Returns:
            int: Total de usuários.
        """

        stmt = select(self.model)

        if filters is not None:
            stmt = self.get_select(stmt, filters)

        stmt = select(func.count()).select_from(stmt.subquery())

        result = await self.db.execute(stmt)
        return result.scalar() or 0

    @abstractmethod
    def get_select(
        self,
        stmt: Select,
        filters: BaseModel,
    ) -> Select: ...
