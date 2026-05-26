import urllib.request
import ssl
import os

ssl._create_default_https_context = ssl._create_unverified_context

# Try multiple URLs for the model
urls = [
    'https://github.com/google-ai-edge/mediapipe/raw/master/mediapipe/tasks/python/test_data/face_landmarker.task',
]

output_file = 'face_landmarker.task'

for url in urls:
    try:
        print(f'Trying: {url}')
        urllib.request.urlretrieve(url, output_file)
        file_size = os.path.getsize(output_file)
        print(f'SUCCESS - Downloaded {file_size} bytes')
        break
    except Exception as e:
        print(f'Failed: {type(e).__name__}: {e}')
        # Try to remove partial file
        try:
            os.remove(output_file)
        except:
            pass
else:
    print('\nAll download attempts failed. Please manually download from:')
    print('https://github.com/google-ai-edge/mediapipe/raw/master/mediapipe/tasks/python/test_data/face_landmarker.task')
