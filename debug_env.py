from decouple import config, Config, RepositoryEnv
import os

print(f"Current Working Directory: {os.getcwd()}")
print(f"Checking for .env file: {os.path.exists('.env')}")

try:
    user = config('EMAIL_HOST_USER', default='NOT_FOUND')
    password = config('EMAIL_HOST_PASSWORD', default='NOT_FOUND')
    print(f"EMAIL_HOST_USER: {user}")
    print(f"EMAIL_HOST_PASSWORD: {password}")
except Exception as e:
    print(f"Error reading config: {e}")
