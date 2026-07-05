class UserProfile:
    def __init__(self, user_id, city, school, department, skill1, skill2, skill3, profile_pic):
        self._user_id = user_id
        self._city = city
        self._school = school
        self._department = department
        self._skill1 = skill1
        self._skill2 = skill2
        self._skill3 = skill3
        self._profile_pic = profile_pic
    

    def get_user_id(self):
        return self._user_id


    def get_city(self):

        if self._city:
            return self._city.upper()
        return "CITY NOT SPECIFIED"

    def set_city(self, city):
        if city and len(city.strip()) > 0:
            self._city = city
        else:
            print("Error: City name cannot be empty.")


    def get_school(self):
        if self._school:
            return self._school.upper()
        return "SCHOOL NOT SPECIFIED"

    def set_school(self, school):
        self._school = school if school else "Not Specified"


    def get_department(self):
        if self._department:
            return self._department.upper()
        return "DEPARTMENT NOT SPECIFIED"

    def set_department(self, department):
        self._department = department

    def get_skill1(self):
        return self._skill1 if self._skill1 else "None"
    
    def set_skill1(self, skill): self._skill1 = skill

    def get_skill2(self): 
        return self._skill2 if self._skill2 else "None"
    
    def set_skill2(self, skill): self._skill2 = skill

    def get_skill3(self): 
        return self._skill3 if self._skill3 else "None"
    
    def set_skill3(self, skill): self._skill3 = skill

    def get_profile_pic(self):
        return self._profile_pic
    
    def set_profile_pic(self, path):
        self._profile_pic = path