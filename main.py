from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import librosa
import numpy as np
import tempfile
import os
import json

app = FastAPI()

# 允许 Vercel 的前端访问 (CORS)
# 上线后把 "*" 改成你的 Vercel 域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze_song(file: UploadFile = File(...)):
    # 创建临时文件保存上传的音频
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
        temp_file.write(await file.read())
        temp_path = temp_file.name

    try:
        # --- 这里的代码和之前给你的一样 ---
        # 1. 加载音频 (为了速度，限制时长或采样率)
        y, sr = librosa.load(temp_path, sr=22050, duration=180) # 限制读取前3分钟防止超时

        # 2. 分离打击乐
        y_harmonic, y_percussive = librosa.effects.hpss(y)

        # 3. 提取鼓点
        onset_env = librosa.onset.onset_strength(y=y_percussive, sr=sr)
        onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, backtrack=True)
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)

        # 4. 获取 BPM
        tempo, _ = librosa.beat.beat_track(y=y_percussive, sr=sr)

        notes = []
        for t in onset_times:
            notes.append({
                "time": int(t * 1000),
                "type": "tap",
                "lane": np.random.randint(0, 4)
            })

        return {
            "metadata": {
                "bpm": float(tempo),
                "total_notes": len(notes)
            },
            "notes": notes
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # 清理临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)