class Comment:
    def __init__(self, comment_id, post_id, user_id, user_name, text):
        self._comment_id = comment_id
        self._post_id = post_id
        self._user_id = user_id
        self._user_name = user_name
        self._text = text


    def get_comment_id(self): return self._comment_id
    def get_post_id(self): return self._post_id
    def get_user_id(self): return self._user_id
    def get_user_name(self): return self._user_name
    def get_text(self): return self._text


    def set_text(self, new_text):
        if new_text.strip():
            self._text = new_text