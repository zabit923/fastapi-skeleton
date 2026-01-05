import uuid
from typing import Optional
from datetime import datetime

from botocore.client import BaseClient
from fastapi import UploadFile, HTTPException

from source.config.settings import settings
from source.errors.general import GeneralCustomError
from source.services.compress_image import compress_image_bytes_new


class FileServiceImpl:
    def __init__(
        self,
        s3_client: BaseClient,
    ) -> None:
        self._s3_client = s3_client

    async def save_file(
        self,
        file: UploadFile,
        path_prefix: str,
    ) -> str:
        """
        Проверяет тип файла и сохраняет его в S3.
        """

        await self._check_entry_type(file_type=file.content_type)
        file_name = await self._get_file_uuid_name(file_name=file.filename)
        s3_file_key = await self._construct_s3_file_key(
            path_prefix=path_prefix,
            file_name=file_name,
        )
        key = await self._write_to_s3(
            file=file,
            key=s3_file_key,
        )
        path_to_file = f"{settings.aws.url_prefix}{settings.aws.bucket_name}/{key}"
        return path_to_file

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        key = file_path.replace(settings.aws.url_prefix, "", 1)
        try:
            await self._s3_client.delete_object(
                Bucket=settings.aws.bucket_name,
                Key=key,
            )
        except self._s3_client.exceptions.NoSuchKey as e:
            raise GeneralCustomError(
                text="File not found",
                error=str(e),
                model_name=None,
                model_id=None,
            )
        return True

    async def replace_file(
        self,
        old_file_path: str,
        new_file: UploadFile,
    ) -> str:
        try:
            await self.delete_file(
                file_path=old_file_path,
            )
        except HTTPException as e:
            raise GeneralCustomError(
                text="Old file not found",
                error=str(e),
                model_name=None,
                model_id=None,
            )

        old_key_without_filename = "/".join(
            old_file_path.replace(settings.aws.url_prefix, "", 1).split("/")[:-1]
        )
        new_filename = await self._get_file_uuid_name(file_name=new_file.filename)
        new_key = f"{old_key_without_filename}/{new_filename}"
        new_key = await self._write_to_s3(
            file=new_file,
            key=new_key,
        )
        return settings.aws.url_prefix + new_key

    async def _check_entry_type(
        self,
        file_type: Optional[str],
    ) -> None:
        """
        Проверяет тип файла на допустимость.
        """
        if file_type:
            if file_type in settings.media_types.accessed:
                return
        raise GeneralCustomError(
            text="File type wrong",
            error=f"cur type: {file_type}",
            model_name=None,
            model_id=None,
        )

    async def _write_to_s3(
        self,
        file: UploadFile,
        key: str,
        compress: bool = True,
    ) -> str:
        """
        Загружает сжатое содержимое загружаемого файла в S3.
        """

        if compress:
            file.file = await compress_image_bytes_new(file.file)
            key = f"{key.rsplit('.', maxsplit=1)[0]}.webp"

        await self._s3_client.upload_fileobj(
            Fileobj=file.file,
            Bucket=settings.aws.bucket_name,
            Key=key,
        )
        file.file.seek(0)
        return key

    async def _get_file_uuid_name(
        self,
        file_name: Optional[str],
    ) -> str:
        """
        Генерирует и возвращает имя для сохранения файла.
        """

        if file_name:
            extension = file_name.split(".")[-1]
            return f"{uuid.uuid4()}.{extension}"
        raise GeneralCustomError(
            text="File name error",
            error=f"cur name: {file_name}",
            model_name=None,
            model_id=None,
        )

    async def _get_str_data(self) -> str:
        """
        Получает текущую дату в формате 'ГГГГ_ММ' по Московскому времени.
        """

        now = datetime.now(tz=settings.tz)
        return now.strftime("%Y_%m")

    async def _construct_s3_file_key(
        self,
        path_prefix: str,
        file_name: str,
    ) -> str:
        """
        Создает ключ для файла в S3 на основе префикса пути и имени файла.
        """

        date_prefix = await self._get_str_data()
        result = f"{path_prefix}/{date_prefix}/{file_name}"
        return result
