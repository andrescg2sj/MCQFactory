
import argparse
from mcqfactory.network.client import UserConnection
from mcqfactory.utils.userprofiles import load_user_profile

PROFILE_PATH = "" #See devel repo

DEFAULT_PORT = "8080"

if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='optexp')
    parser.add_argument('filename', help='text help')
    parser.add_argument('-d', '--domain', help='domain help', default="localhost")
    parser.add_argument('-p', '--port', help='port help', default=DEFAULT_PORT)

    args = parser.parse_args()
    print("filename:", args.filename)
    print("domain:", args.domain)
    print("port:", args.port)

    profile = load_user_profile(PROFILE_PATH)
    conn = UserConnection(profile["username"],profile["password"],
                          domain=args.domain, port=int(args.port))
    conn.upload_result(args.filename)

   
