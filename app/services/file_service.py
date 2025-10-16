from typing import List, Optional, BinaryIO
from fastapi import UploadFile, HTTPException, status
from pathlib import Path
import aiofiles
import uuid
import os
from PIL import Image
import io

from app.core.config import settings


class FileService:
    def __init__(self):

        self.upload_dir = Path("uploads")
        self.max_file_size = 10 * 1024 * 1024  # 10 МБ
        self.allowed_image_types = {"image/jpeg", "image/png", "image/gif", "image/webp"}
        self.allowed_document_types = {"application/pdf", "text/plain"}
        
        # Создание директорий для загрузки
        self.upload_dir.mkdir(exist_ok=True)
        (self.upload_dir / "images").mkdir(exist_ok=True)
        (self.upload_dir / "documents").mkdir(exist_ok=True)
        (self.upload_dir / "temp").mkdir(exist_ok=True)
    
    async def upload_image(
        self, 
        *, 
        file: UploadFile, 
        resize: bool = True,
        max_width: int = 1200,
        max_height: int = 1200
    ) -> dict:
        """Загрузка и обработка файла изображения"""
        # Проверка файла
        await self._validate_file(file, self.allowed_image_types)
        
        # Генерация уникального имени файла
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_path = self.upload_dir / "images" / unique_filename
        
        try:
            # Чтение содержимого файла
            content = await file.read()
            
            # Обработка изображения при необходимости
            if resize:
                content = await self._resize_image(content, max_width, max_height)
            
            # Сохранение файла
            async with aiofiles.open(file_path, "wb") as f:
                await f.write(content)
            
            # Генерация миниатюры
            thumbnail_path = await self._create_thumbnail(file_path)
            
            return {
                "filename": unique_filename,
                "original_filename": file.filename,
                "file_path": str(file_path),
                "file_url": f"/uploads/images/{unique_filename}",
                "thumbnail_url": f"/uploads/images/thumbnails/{thumbnail_path.name}" if thumbnail_path else None,
                "file_size": len(content),
                "content_type": file.content_type
            }
            
        except Exception as e:
            # Очистка файла, если что-то пошло не так
            if file_path.exists():
                file_path.unlink()
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Не удалось загрузить изображение: {str(e)}"
            )
    
    async def upload_multiple_images(
        self, 
        *, 
        files: List[UploadFile],
        max_files: int = 10
    ) -> List[dict]:
        """Загрузка нескольких файлов изображений"""
        if len(files) > max_files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Максимум {max_files} файлов разрешено"
            )
        
        results = []
        uploaded_files = []
        
        try:
            for file in files:
                result = await self.upload_image(file=file)
                results.append(result)
                uploaded_files.append(Path(result["file_path"]))
            
            return results
            
        except Exception as e:
            # Очистка загруженных файлов, если что-то пошло не так
            for file_path in uploaded_files:
                if file_path.exists():
                    file_path.unlink()
            
            raise e
    
    async def upload_document(
        self, 
        *, 
        file: UploadFile
    ) -> dict:
        """Загрузка файла документа"""
        # Проверка файла
        await self._validate_file(file, self.allowed_document_types)
        
        # Генерация уникального имени файла
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_path = self.upload_dir / "documents" / unique_filename
        
        try:
            # Сохранение файла
            async with aiofiles.open(file_path, "wb") as f:
                content = await file.read()
                await f.write(content)
            
            return {
                "filename": unique_filename,
                "original_filename": file.filename,
                "file_path": str(file_path),
                "file_url": f"/uploads/documents/{unique_filename}",
                "file_size": len(content),
                "content_type": file.content_type
            }
            
        except Exception as e:
            # Очистка файла, если что-то пошло не так
            if file_path.exists():
                file_path.unlink()
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Не удалось загрузить документ: {str(e)}"
            )
    
    async def delete_file(self, *, file_path: str) -> bool:
        """Удаление файла из хранилища"""
        try:
            path = Path(file_path)
            if path.exists() and path.is_relative_to(self.upload_dir):
                path.unlink()
                
                # Также удаление миниатюры, если она существует
                if "images" in str(path):
                    thumbnail_path = self._get_thumbnail_path(path)
                    if thumbnail_path.exists():
                        thumbnail_path.unlink()
                
                return True
            return False
            
        except Exception as e:
            print(f"Не удалось удалить файл {file_path}: {str(e)}")
            return False
    
    async def delete_multiple_files(self, *, file_paths: List[str]) -> dict:
        """Удаление нескольких файлов"""
        results = {}
        
        for file_path in file_paths:
            results[file_path] = await self.delete_file(file_path=file_path)
        
        return results
    
    def get_file_url(self, *, filename: str, file_type: str = "images") -> str:
        """Получение URL файла"""
        return f"/uploads/{file_type}/{filename}"
    
    async def _validate_file(
        self, 
        file: UploadFile, 
        allowed_types: set
    ) -> None:
        """Проверка загруженного файла"""
        # Проверка размера файла
        if hasattr(file, 'size') and file.size > self.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Размер файла превышает лимит {self.max_file_size // (1024*1024)} МБ"
            )
        
        # Проверка типа содержимого
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Тип файла {file.content_type} не разрешен"
            )
        
        # Проверка имени файла
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Имя файла обязательно"
            )
    
    async def _resize_image(
        self, 
        content: bytes, 
        max_width: int, 
        max_height: int
    ) -> bytes:
        """Изменение размера изображения до максимальных размеров"""
        try:
            # Открытие изображения
            image = Image.open(io.BytesIO(content))
            
            # Расчет нового размера с сохранением соотношения сторон
            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Сохранение измененного изображения
            output = io.BytesIO()
            format = image.format or 'JPEG'
            image.save(output, format=format, quality=85, optimize=True)
            
            return output.getvalue()
            
        except Exception as e:
            # Если изменение размера не удалось, возврат оригинального содержимого
            print(f"Не удалось изменить размер изображения: {str(e)}")
            return content
    
    async def _create_thumbnail(
        self, 
        file_path: Path, 
        size: tuple = (300, 300)
    ) -> Optional[Path]:
        """Создание миниатюры для изображения"""
        try:
            # Создание директории миниатюр
            thumbnail_dir = file_path.parent / "thumbnails"
            thumbnail_dir.mkdir(exist_ok=True)
            
            # Генерация имени файла миниатюры
            thumbnail_filename = f"thumb_{file_path.name}"
            thumbnail_path = thumbnail_dir / thumbnail_filename
            
            # Создание миниатюры
            with Image.open(file_path) as image:
                image.thumbnail(size, Image.Resampling.LANCZOS)
                image.save(thumbnail_path, quality=85, optimize=True)
            
            return thumbnail_path
            
        except Exception as e:
            print(f"Не удалось создать миниатюру: {str(e)}")
            return None
    
    def _get_thumbnail_path(self, file_path: Path) -> Path:
        """Получение пути к миниатюре для изображения"""
        thumbnail_dir = file_path.parent / "thumbnails"
        thumbnail_filename = f"thumb_{file_path.name}"
        return thumbnail_dir / thumbnail_filename
    
    async def get_file_info(self, *, file_path: str) -> Optional[dict]:
        """Получение информации о файле"""
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            stat = path.stat()
            
            return {
                "filename": path.name,
                "file_path": str(path),
                "file_size": stat.st_size,
                "created_at": stat.st_ctime,
                "modified_at": stat.st_mtime,
                "is_image": path.suffix.lower() in {".jpg", ".jpeg", ".png", ".gif", ".webp"}
            }
            
        except Exception as e:
            print(f"Не удалось получить информацию о файле: {str(e)}")
            return None
    
    async def cleanup_temp_files(self, *, older_than_hours: int = 24) -> int:
        """Очистка временных файлов старше указанного количества часов"""
        import time
        
        temp_dir = self.upload_dir / "temp"
        if not temp_dir.exists():
            return 0
        
        cutoff_time = time.time() - (older_than_hours * 3600)
        deleted_count = 0
        
        try:
            for file_path in temp_dir.iterdir():
                if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                    file_path.unlink()
                    deleted_count += 1
            
            return deleted_count
            
        except Exception as e:
            print(f"Не удалось очистить временные файлы: {str(e)}")
            return 0


# Create service instance
file_service = FileService()