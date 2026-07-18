import os
import io
from flask import Flask, render_template, request, jsonify, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__)

def get_bypass_opts():
    """Cloud production environment bypass aur user-agent headers."""
    return {
        'nocheckcertificate': True,
        'socket_timeout': 90,
        'retries': 15,
        'check_formats': False,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    }

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/scan', methods=['POST'])
def scan_link():
    data = request.json or {}
    url = data.get('url')
    
    if not url:
        return jsonify({"status": "error", "message": "Link missing hai!"}), 400
        
    opts = get_bypass_opts()
    if "xhamster" in url:
        opts['http_headers'] = {'Referer': 'https://xhamster46.desi/'}

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            
            video_list = []
            audio_list = []
            
            for f in formats:
                fid = f.get('format_id', '')
                ext = f.get('ext', 'mp4')
                res = f.get('resolution') or f.get('format_note') or 'Unknown'
                size_bytes = f.get('filesize') or f.get('filesize_approx') or 0
                size_mb = f"{size_bytes / (1024 * 1024):.2f} MB" if size_bytes > 0 else "Unknown Size"

                # Progressive streams selection (Video + Audio Fused)
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    if fid and (ext in ['mp4', 'webm'] or 'h264' in str(fid)):
                        video_list.append({"id": fid, "quality": res, "format": ext, "size": size_mb})
                
                # Pure audio streams extraction logic
                if f.get('acodec') != 'none' and (f.get('vcodec') == 'none' or 'h264' in str(fid)):
                    audio_list.append({"id": fid, "quality": "Audio Track" if f.get('vcodec') == 'none' else f"Audio {res}", "format": "mp3", "size": size_mb})
                    
            return jsonify({
                "status": "success",
                "title": info.get('title', 'Untitled Media'),
                "thumbnail": info.get('thumbnail', ''),
                "video_streams": video_list,
                "audio_streams": audio_list
            })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/download', methods=['POST'])
def execute_download():
    """Cloud stream downloader pipeline. Direct mobile storage streaming."""
    data = request.json or {}
    url = data.get('url')
    stream_id = data.get('stream_id')
    
    if not url or not stream_id:
        return jsonify({"status": "error", "message": "Parameters missing hain!"}), 400

    # Temporary unique path allocation inside cloud instance
    temp_filename = f"dl_{stream_id}"
    opts = get_bypass_opts()
    opts.update({
        'format': stream_id,
        'outtmpl': f"{temp_filename}.%(ext)s",
        'noplaylist': True
    })
    
    if "xhamster" in url:
        opts['http_headers'] = {'Referer': 'https://xhamster46.desi/'}

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            # Real file extension resolution after cloud download completion
            actual_ext = info.get('ext', 'mp4')
            downloaded_file_path = f"{temp_filename}.{actual_ext}"
            
            if os.path.exists(downloaded_file_path):
                # Memory transmission buffer integration
                return_data = io.BytesIO()
                with open(downloaded_file_path, 'rb') as fo:
                    return_data.write(fo.read())
                return_data.seek(0)
                
                # Cleanup cloud disk space instantly
                os.remove(downloaded_file_path)
                
                # Browser file delivery protocol
                return send_file(
                    return_data,
                    mimetype='application/octet-stream',
                    as_attachment=True,
                    download_name=f"{info.get('title', 'video')}.{actual_ext}"
                )
            else:
                return jsonify({"status": "error", "message": "File processing timeout on cloud server!"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Cloud variable environment port configuration selection
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
