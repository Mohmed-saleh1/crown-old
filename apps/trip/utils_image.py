import math

from django.core.exceptions import ValidationError


def validate_image(image):
    file_size = image.file.size

    limit_mb = 5
    if file_size > limit_mb * 1024 * 1024:
        raise ValidationError(
            "Max size of file is {} MB. Your file size is {} MB".format(limit_mb, math.ceil(file_size / 1024 / 1024)))
