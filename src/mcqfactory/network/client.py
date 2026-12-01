
import requests

UPLOAD_URL = "http://localhost:8080/upload"

def upload_file(filename):
    """
    No credentials
    """
    files = {'myFile': open(filename, 'rb')}

    r = requests.post(UPLOAD_URL, files=files)
    print(r.text)


#TODO: use HTTP parameters?
def secure_upload_file(filename, category,user,password, domain="localhost", port=80,service="autoupload",assign: str = None, form : str = None):
    """
    Secured upload
    """
    url = f"http://{domain}:{port}/{service}"
    files = {'file': open(filename, 'rb')}

    data = {"category": category, "username": user, "password":password}
    if assign:
        data["assign"] = assign
    if form:
        data["form"] = form
    r = requests.post(url, files=files,data=data)
    print(r.text)


class UserConnection:

    def __init__(self, username, password, domain="localhost", port=80):

        self.username = username
        self.password = password
        self.domain = domain
        self.port = port

    def get_url(self):
        return f"http://{self.domain}:{self.port}/"


    def upload_execution_register(self, filename,assign: str = None, form : str = None):
        #TODO: configure connection parameters
        secure_upload_file(filename, "execution", self.username, self.password, domain=self.domain, port=self.port, assign=assign, form=form)
        pass

    def upload_result(self, filename,assign: str = None, form : str = None):
        #TODO: configure connection parameters
        secure_upload_file(filename, "result", self.username, self.password,domain=self.domain, port=self.port, assign=assign, form=form)
        pass


    def assign_task(self, path, username, formname):
        url = f"http://{self.domain}:{self.port}/addtask?username={username}&path={path}&form={formname}"
        print(url)
        r = requests.get(url)
        print(r)