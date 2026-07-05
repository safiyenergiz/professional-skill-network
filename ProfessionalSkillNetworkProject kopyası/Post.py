from Comment import Comment
class Post:

    def __init__(self, post_id, post_content, post_image, user_id, user_name, created_at):
        self._post_id = post_id
        self._post_content = post_content
        self._post_image = post_image
        self._user_id = user_id
        self._user_name = user_name
        self._created_at = created_at
        

    def get_post_id(self):
        return self._post_id

    def get_content(self):
        return self._post_content

    def get_image_path(self):
        return self._post_image

    def get_user_id(self):
        return self._user_id

    def get_user_name(self):
        return self._user_name

    def get_date(self):

        return str(self._created_at) if self._created_at else "No Date"