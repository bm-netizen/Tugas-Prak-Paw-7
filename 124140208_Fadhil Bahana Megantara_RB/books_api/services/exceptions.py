class ServiceError(Exception):
    """Error logika bisnis. View memetakannya ke status HTTP."""

    status_code = 400

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(ServiceError):
    """Data tidak ditemukan atau sudah dihapus (404)."""

    status_code = 404


class ConflictError(ServiceError):
    """Data bentrok dengan aturan bisnis, mis. ISBN/email duplikat (400)."""

    status_code = 400
