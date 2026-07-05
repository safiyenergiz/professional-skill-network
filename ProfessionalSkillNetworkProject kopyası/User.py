import bcrypt

class User:
    def __init__(self, name=None, surname=None, email=None, password=None, user_id=None):
        self._name = name
        self._surname = surname
        self._email = email
        self._password = password
        self._user_id = user_id
    
    def get_name(self):
        return self._name.upper()
    def set_name(self,name):
        self._name=name
    def get_surname(self):
        return self._surname.upper()
    def set_surname(self,surname):
        self._surname =surname 
    def get_email(self):
        return self._email 
    def set_email(self,email):
        self._email=email
    def get_password(self):
        return self._password
    def set_password(self,password):
        self._password=password
    def get_user_id(self):
        return self._user_id
    def set_user_id(self,user_id):
        self._user_id = user_id


    @staticmethod
    def hash_password(plain_text_password):
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(plain_text_password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @staticmethod
    def check_password(plain_text_password, hashed_password):
        try:

            if isinstance(plain_text_password, str):
                plain_text_password = plain_text_password.encode('utf-8')


            if isinstance(hashed_password, str):
                hashed_password = hashed_password.encode('utf-8')


            return bcrypt.checkpw(plain_text_password, hashed_password)
            
        except Exception as e:
            print(f"An error occurred while verifying the password: {e}")
            return False
    
    def Is_password_Good(text_password):

        if len(text_password) <= 8:
         return False
    

        has_upper = any(char.isupper() for char in text_password)
    

        has_lower = any(char.islower() for char in text_password)

        if has_upper and has_lower:
            return True
        else:
            return False

    @staticmethod
    def check_email(text_email):
        if "@" in text_email and ".com" in text_email:
            return True
        else :
            return False