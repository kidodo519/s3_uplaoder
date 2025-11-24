import os
import boto3
import yaml
from glob import glob
import shutil
import requests
import traceback
import pandas as pd
import chardet
import jaconv


def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        result = chardet.detect(f.read())
    return result['encoding']


def upload_to_s3(path, bucket, object_name=None):

    if object_name is None:
        object_name = path

    s3_client = boto3.client(
        's3',
        aws_access_key_id = config['s3_info']['access_key_id'],
        aws_secret_access_key = config['s3_info']['secret_access_key']
    )

    try:
        s3_client.upload_file(path, bucket, object_name)
        print(f"Successfully uploaded {file_name} to {bucket}/{object_name}")
    except Exception as e:
        print(f"S3 Upload Error: {e}")
        return False
    return True

def main(path, bucket, file_name):
    if upload_to_s3(path, bucket, file_name):
        print("Upload succeeded.")
        shutil.move(path, output_dir)

    else:
        print("Upload failed.")
        msg = traceback.format_exc()
        print(msg)


if __name__ == "__main__":
    base_path = os.path.dirname(__file__)
    config_path = os.path.join(base_path, 'config.yaml')
    with open(config_path, 'r', encoding='utf-8') as fp:
            config = yaml.safe_load(fp)

    input_dir = os.path.join(base_path, config['csv']['input_directory'])
    output_dir = os.path.join(base_path, config['csv']['output_directory'])
    csv_path_list = glob(os.path.join(input_dir, '*.csv'))

    for path in csv_path_list:
        file_name = config['s3_info']['file_name'] + os.path.basename(path)

        main(path, config['s3_info']['bucket_name'], file_name)
