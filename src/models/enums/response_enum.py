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
    PROJECT_NOT_FOUND="project_not_found"
    INSERT_INTO_VECTOR_DB_FAILED="insert_into_vector_db_failed"
    INSERT_INTO_VECTOR_DB_SUCESS="insert_into_vector_db_success"
    VECTOR_DB_COLLECTION_RETRIVED_SUCCESS="vector_db_collection_retrieved_success"
    VECTOR_DB_COLLECTION_RETRIVED_FAILED="vector_db_collection_retrieved_failed"
    VECTOR_DB_SEARCH_FAILED="vector_db_search_failed"
    VECTOR_DB_SEARCH_SUCCESS="vector_db_search_success"