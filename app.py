from flask import Flask, jsonify, request, render_template
from dotenv import load_dotenv

import os
from azure.storage.blob import BlobServiceClient, BlobClient, ContainerClient
load_dotenv()  # reads .env into process env

app = Flask(__name__)
blob_service_client = BlobServiceClient.from_connection_string(os.environ.get('AZURE_STORAGE_CONNECTION_STRING'))
CONTAINER_NAME = "images-demo"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/v1/health')
def api():
    return jsonify({
        'status': 'ok'
    }),200

@app.route('/api/v1/upload', methods=['POST'])
def upload():
    file = request.files['file']
    try:
        container_client = blob_service_client.get_container_client(CONTAINER_NAME)
        container_client.upload_blob(file.filename, file)
    except Exception as e:
        return jsonify({
            'error': str(e)
        }),500
    return jsonify(
        { "ok": True, "url": container_client.url + '/'+ file.filename }),200

@app.route('/api/v1/gallery', methods=['GET'])
def gallery():
    try:
        container_client = blob_service_client.get_container_client(CONTAINER_NAME)
        blobs = container_client.list_blobs()
        return jsonify({
         "ok": True, "gallery": [f'{container_client.url}/{blob.name}' for blob in blobs ]}),200
    except Exception as e:
        return jsonify({'error':str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)