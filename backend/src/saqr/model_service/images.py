"""Finite native image inputs for the existing shared commercial Model Service."""
from dataclasses import dataclass
import base64
import hashlib
import re

MAX_IMAGES = 4
MAX_IMAGE_BYTES = 131072
MAX_TOTAL_IMAGE_BYTES = 524288
MAX_IMAGE_PIXELS = 1638400
MAX_DIMENSION = 1280


@dataclass(frozen=True)
class ModelImage:
    document_id: str
    page: int
    original_sha256: str
    media_type: str
    data: bytes
    width: int
    height: int

    def __post_init__(self):
        if (not isinstance(self.document_id, str)
                or not re.fullmatch(r'[A-Za-z0-9_-]{1,160}', self.document_id)
                or type(self.page) is not int or not 1 <= self.page <= 10000
                or not isinstance(self.original_sha256, str)
                or not re.fullmatch(r'[0-9a-f]{64}', self.original_sha256)
                or self.media_type not in {'image/png', 'image/jpeg'}
                or type(self.data) is not bytes or not 0 < len(self.data) <= MAX_IMAGE_BYTES
                or any(type(n) is not int or not 0 < n <= MAX_DIMENSION for n in (self.width, self.height))
                or self.width * self.height > MAX_IMAGE_PIXELS):
            raise ValueError('Image input exceeds the declared native image bounds')

    def metadata(self):
        return {'id': f'{self.document_id}:page:{self.page}', 'document_id': self.document_id,
                'page': self.page, 'original_sha256': self.original_sha256,
                'image_sha256': hashlib.sha256(self.data).hexdigest(),
                'media_type': self.media_type, 'width': self.width, 'height': self.height}

    @property
    def input_units_bound(self):
        # Reserve the larger full encoded-byte or four-units-per-pixel envelope.
        # This is a conservative admission bound, not a provider billing formula.
        # Native overrun/unknown-usage controls still apply to reported usage.
        return max(4 * ((len(self.data) + 2) // 3), 4 * self.width * self.height) + 4096


def validate_images(images):
    if (type(images) is not tuple or len(images) > MAX_IMAGES
            or any(type(image) is not ModelImage for image in images)):
        raise ValueError('Select at most four complete native image pages')
    ids = [image.metadata()['id'] for image in images]
    if len(set(ids)) != len(ids) or sum(len(image.data) for image in images) > MAX_TOTAL_IMAGE_BYTES:
        raise ValueError('Image inputs repeat a page or exceed the complete byte bound')
    return images


def image_content(prompt, images):
    """Only inline native bytes; no model-accessible external URL or local path."""
    validate_images(images)
    content = [{'type': 'text', 'text': prompt}]
    for image in images:
        content.extend([{'type': 'text', 'text': 'Native source image: ' + image.metadata()['id']},
                        {'type': 'image_url', 'image_url': {
                            'url': 'data:' + image.media_type + ';base64,' + base64.b64encode(image.data).decode('ascii'),
                            'detail': 'high'}}])
    return content


def require_current_images(repository, case_id, images):
    """Reopen the current native original, never accept caller-supplied pixels."""
    validate_images(images)
    if not images:
        return
    if repository is None or not case_id:
        raise PermissionError('Image processing requires its current native case and source')
    from saqr.integrations.documents.images import document_images
    current = tuple(image for document_id in dict.fromkeys(image.document_id for image in images)
                    for image in document_images(repository, case_id, document_id))
    if current != images:
        raise PermissionError('The complete selected original images changed; start a new reviewed request')
