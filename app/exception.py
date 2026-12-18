class LinkNotFound(BaseException):
  pass

class UserNotFound(BaseException):
  pass

class OwnerNotMatch(BaseException):
  pass

class EmailAlereadyExists(BaseException):
  pass

class UsernameAlreadyExists(BaseException):
  pass

class InvalidCredentials(BaseException):
  pass

class ShortCodeGenerationFailed(Exception):
  pass
