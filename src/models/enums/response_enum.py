from enum import Enum

class ResponseEnum(Enum):
    FILE_TYPE_NOT_SUPPORTED="file_type_not_supported"
    FILE_SIZE_EXCEEDS_LIMIT="file_size_exceeds_limit"
    FILE_VALIDATED_SUCCESS="file_validated_success"
    FILE_UPLOADED_SUCCESS="file_uploaded_success"
    FILE_UPLOADED_FAILED="file_uploaded_failed"
    FILE_PROCESSING_FAILED="file_processing_failed"
    FILE_PROCESSING_SUCCESS="file_processing_success"
    NO_FILE_TO_PROCESS="no_file_to_process"
    FILE_ID_ERROR="file_id_error"