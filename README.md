# Video học tiếng Anh đơn giản

Một tool Python chạy local để tạo video từ đoạn script tiếng Anh.

## Yêu cầu

- Python 3.9+
- ffmpeg được cài đặt và có trong PATH

## Cài đặt

```bash
python -m pip install -r requirements.txt
```

## Chạy

```bash
python video_tool.py --text "Hello, this is a short English script." --output learn_video.mp4
```

Hoặc dùng file input:

```bash
python video_tool.py --file script.txt --output learn_video.mp4
```

## Giao diện người dùng (UI)

Chạy file sau để mở giao diện:

```bash
python video_tool_ui.py
```

Sau đó nhập đoạn script, chọn tên file đầu ra và nhấn `Tạo video`.

## Web server

Bạn có thể chạy một phiên bản web bằng Flask để truy cập từ trình duyệt trên máy tính hoặc điện thoại trong cùng mạng.

```bash
python app.py
```

Mở trình duyệt trên máy tính:

```bash
http://127.0.0.1:5000
```

Trên điện thoại, dùng địa chỉ IP của máy tính đang chạy server, ví dụ:

```bash
http://192.168.1.100:5000
```

> Lưu ý: GitHub chỉ lưu mã nguồn và không chạy trực tiếp ứng dụng Python. Để truy cập từ điện thoại bạn cần chạy server trên máy tính hoặc trên dịch vụ cloud có hỗ trợ Python.

## Ghi chú

- `pyttsx3` tạo giọng đọc offline trên máy tính của bạn.
- Nếu gặp lỗi `ffmpeg`, hãy cài ffmpeg và đảm bảo `ffmpeg` có thể chạy từ terminal.
- Video sẽ dùng ảnh nền trong thư mục `backgrounds/` nếu có, còn không sẽ dùng nền gradient màu ngẫu nhiên.
- Trên Windows, để sử dụng phương pháp TTS đáng tin cậy, hãy cài `pywin32`:

```powershell
py -3 -m pip install pywin32
```

Nếu `pywin32` được cài, tool sẽ ưu tiên dùng SAPI để ghi WAV (thường không giữ file mở).

- Giảm text mỗi slide: dùng tham số `--max-chars` để điều chỉnh số ký tự tối đa trên mỗi slide (mặc định 80). Ví dụ:

```powershell
py -3 video_tool.py --text "Long script..." --max-chars 60 --output out.mp4
```

Bạn cũng có thể thay đổi `Max chars/slide` trong giao diện GUI trước khi tạo video.

- Tạo ảnh nền sample:

```powershell
py -3 generate_backgrounds.py
```

  Các file ảnh sẽ nằm trong thư mục `backgrounds/`, tool sẽ tự động dùng chúng nếu có.