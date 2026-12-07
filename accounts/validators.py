from django.core.exceptions import ValidationError

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image_format(upload):
    """Accept only real JPEG, PNG or WEBP images (checked by Pillow, not the file name)."""
    image = getattr(upload, "image", None)
    if image is not None and image.format not in ALLOWED_IMAGE_FORMATS:
        raise ValidationError("Upload a JPEG, PNG or WEBP image.")
