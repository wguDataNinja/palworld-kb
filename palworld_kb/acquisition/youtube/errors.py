from __future__ import annotations


class YouTubeAcquisitionError(RuntimeError):
    retryable = False
    permanent = False


class MissingCredentialsError(YouTubeAcquisitionError):
    retryable = False
    permanent = True


class MetadataProviderError(YouTubeAcquisitionError):
    retryable = False
    permanent = False


class MetadataNotFound(MetadataProviderError):
    retryable = False
    permanent = True


class MetadataTransportError(MetadataProviderError):
    retryable = True
    permanent = False


class TranscriptProviderError(YouTubeAcquisitionError):
    retryable = False
    permanent = False


class TranscriptDisabled(TranscriptProviderError):
    retryable = False
    permanent = True


class TranscriptNotFound(TranscriptProviderError):
    retryable = False
    permanent = True


class TranscriptTransportError(TranscriptProviderError):
    retryable = True
    permanent = False


class ArtifactValidationError(YouTubeAcquisitionError):
    retryable = False
    permanent = True

