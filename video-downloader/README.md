# Video Downloader (Windows)

YouTube, Facebook, Instagram আর TikTok থেকে ভিডিও নামানোর ছোট একটা অ্যাপ। জানালায় লিংক বসিয়ে কোয়ালিটি বাছাই করে Download চাপলেই নামে। ভেতরে yt-dlp আর ffmpeg কাজ করে।

## একবার যা লাগবে
PowerShell-এ এই তিনটা কমান্ড চালান:
```
winget install yt-dlp.yt-dlp --scope machine
winget install Gyan.FFmpeg --scope machine
winget install DenoLand.Deno --scope machine
```

## চালানো
1. `VideoDownloader.ps1` আর `Video Downloader.bat` একই ফোল্ডারে রাখুন।
2. **`Video Downloader.bat`**-এ ডাবল-ক্লিক করুন।
3. লিংক বসান (বা **Paste** চাপুন), কোয়ালিটি বাছুন, তারপর **Download** চাপুন।
4. নামানো শেষ হলে ফোল্ডার নিজে থেকেই খুলে যাবে। ফাইল সেভ হয় `C:\yt`-এ, চাইলে ফোল্ডার বদলানো যায়।

## কোয়ালিটি
| অপশন | কী পাবেন |
|---|---|
| 1080p, After Effects-ready | H.264 + AAC MP4। দ্রুত, সাথে সাথে After Effects বা Premiere-এ খোলে |
| 4K / সেরা | সবচেয়ে ভালো কোয়ালিটিতে নামিয়ে H.264-এ কনভার্ট করে (`..._AE.mp4`)। সময় বেশি লাগে |
| 720p | ছোট ফাইল |
| শুধু অডিও | MP3 |

## সমস্যা হলে
- **ডাউনলোড না হলে:** প্রথমে **yt-dlp আপডেট** বাটন চাপুন। YouTube মাঝে মাঝে নিয়ম বদলায়।
- **Permission denied এলে:** সেভ ফোল্ডার `C:\yt` রাখুন। Downloads বা Documents ফোল্ডারে Windows-এর Ransomware Protection লেখা আটকে দিতে পারে।
- **প্রাইভেট ভিডিও** নামবে না, শুধু Public ভিডিও নামে।

নিজের ভিডিও বা অনুমতি আছে এমন ভিডিওই ব্যবহার করুন।
