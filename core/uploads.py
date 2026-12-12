from io import BytesIO
from pathlib import Path

from django import forms
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()


class DiaryImageField(forms.ImageField):
    """Shared policy for new uploads. Existing images are left untouched."""
    formats = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP",
               ".heic": "HEIF", ".heif": "HEIF"}
    limit = 20 * 1024 * 1024
    hint = "Только изображения JPEG, PNG, WebP, HEIC или HEIF до 20 МБ."
    default_error_messages = {
        "invalid_image": "Файл повреждён или не является изображением JPEG, PNG, WebP, HEIC или HEIF.",
        "empty": "Выбран пустой файл. Выберите изображение.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.help_text = self.hint
        self.widget.attrs.update({"accept": ",".join(self.formats), "data-image-limit": self.limit})

    def to_python(self, data):
        if not data:
            return super().to_python(data)
        if data.size > self.limit:
            raise forms.ValidationError("Файл больше 20 МБ. Выберите изображение меньшего размера.")
        expected = self.formats.get(Path(data.name).suffix.lower())
        if not expected:
            raise forms.ValidationError(self.hint)
        upload = super().to_python(data)
        if upload.image.format != expected:
            raise forms.ValidationError("Содержимое файла не соответствует его расширению.")
        if expected == "HEIF":
            return self.convert_heif(upload)
        return upload

    def convert_heif(self, upload):
        """Save the main image as a browser-compatible JPEG without location metadata."""
        output = BytesIO()
        try:
            upload.seek(0)
            with Image.open(upload, formats=["HEIF"]) as image:
                image.load()
                ImageOps.exif_transpose(image, in_place=True)
                if image.mode == "RGBA":
                    rgb = Image.new("RGB", image.size, "white")
                    rgb.paste(image, mask=image.getchannel("A"))
                else:
                    rgb = image.convert("RGB")
                rgb.save(output, format="JPEG", quality=90)
        except (OSError, ValueError, RuntimeError, Image.DecompressionBombError) as exc:
            raise forms.ValidationError(self.error_messages["invalid_image"], code="invalid_image") from exc
        name = Path(upload.name).with_suffix(".jpg").name
        return super().to_python(SimpleUploadedFile(name, output.getvalue(), "image/jpeg"))
