from typing import Protocol

from fastapi import UploadFile


class FileService(Protocol):
    """
    Интерфейс для работы с файлами.
    """

    async def save_file(
        self,
        file: UploadFile,
        path_prefix: str,
    ) -> str:
        """
        Сохранить изображение.
        """
        raise NotImplementedError

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """
        Удалить изображение.
        """
        raise NotImplementedError

    async def replace_file(
        self,
        old_file_path: str,
        new_file: UploadFile,
    ) -> str:
        """
        Заменить изображение.
        """
        raise NotImplementedError
