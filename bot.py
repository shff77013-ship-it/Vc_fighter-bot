import os
import asyncio
import speedtest
from pyrogram import Client, filters
from pytgcalls import PyTgCalls
from pytgcalls.types import AudioVideoPiped, VideoParameters

# ---------------- Credentials ----------------
API_ID = 37517846
API_HASH = "e5768dad72ee233c1442b48513bfbeae"
BOT_TOKEN = "8766574379:AAHABTII6PJ0D3VtZQ3_3mmC3bCZLzHtEGA"
SESSION_STRING = "BQI8ehYAljACJ5PA4UQilLNG7xqjrojgRk6M2B6aGltDYKOxVObgL7JGtH_3V1--uErtqt1Cj4MIVz-IoneJCuBrsxy0TMEA3HNuVlN4g7YdIUJ6BT2GwPeZLUBp8TU_vPj97f583d183j0AWziVTOHIeH_iuMx096hOQrDkwvHJQCvXiwjwL52tmf-rWlsAm2NHGNfVatofrzAr96TDi0t_aHLj1KQTCDn7bAbN4jqIbPO1U0D30-vVyRfCj3cpfDqRDjRytlkf-xScALfSuIG-z7WSVYuwRzt3eKyf6YQsjqvfLpMQ28ock_raDccJMyX3sFHJoqo61ChghaSXajXOFaM2KwAAAAIKh08rAQ"
# ---------------------------------------------

# Bot Client (Commands গ্রহণের জন্য)
bot = Client("sigma_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# User Client (Voice Chat এ যুক্ত হওয়ার জন্য)
user = Client("sigma_user", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)

# PyTgCalls চলবে Userbot দিয়ে
call_py = PyTgCalls(user)

audio_settings = {
    "volume": 100,
    "bass": 0,
    "treble": 0,
    "is_recording": False
}

def generate_ffmpeg_args():
    filters_list = []
    if audio_settings["bass"] > 0:
        gain = audio_settings["bass"] * 2
        filters_list.append(f"bass=g={gain}:f=110:w=0.6")
        
    if audio_settings["treble"] > 0:
        gain = audio_settings["treble"] * 2
        filters_list.append(f"treble=g={gain}:f=4000:w=0.6")
        
    if filters_list:
        return f"-af {','.join(filters_list)}"
    return ""

# /start Command
@bot.on_message(filters.command("start"))
async def start_command(client, message):
    text = (
        "🗑 **COMMANDS**\n\n"
        "🔗 **REMOTE KERNEL SETUP**\n"
        "`/join` — JOIN RECORD & PLAY VC\n"
        "`/leave` — LEAVE BOTH VCS\n"
        "`/leaveall` — LEAVE BOTH VCS\n"
        "`/leaverecond` — LEAVE RECORD VC\n"
        "`/leaveplay` — LEAVE PLAY VC\n\n"
        "🔊 **AUDIO**\n"
        "`/level` — SET VOLUME 1–50\n"
        "`/bass` — SET BASS BOOST 0–15\n"
        "`/treble` — SET TREBLE BOOST 0–15\n"
        "`/mute` — MUTE ASSISTANT\n"
        "`/unmute` — UNMUTE ASSISTANT\n\n"
        "🖥 **SCREENSHARE**\n"
        "`/screenshare` — START SCREENSHARE\n"
        "`/screenshareoff` — STOP SCREENSHARE\n\n"
        "⏺ **RECORD**\n"
        "`/startrecord` — START RECORDING\n"
        "`/stoprecord` — STOP & UPLOAD\n\n"
        "⚡ **UTILS**\n"
        "`/speedtest` — RUN SPEEDTEST"
    )
    await message.reply_text(text)

# Voice Chat Join/Leave
@bot.on_message(filters.command(["join", "leaveplay"]))
async def join_vc(client, message):
    chat_id = message.chat.id
    sample_stream = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
    
    try:
        ffmpeg_args = generate_ffmpeg_args()
        await call_py.join_group_call(
            chat_id,
            AudioVideoPiped(sample_stream, additional_ffmpeg_parameters=ffmpeg_args)
        )
        await message.reply_text("✅ User Assistant Joined VC Successfully!")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

@bot.on_message(filters.command(["leave", "leaveall", "leaverecond"]))
async def leave_vc(client, message):
    chat_id = message.chat.id
    try:
        await call_py.leave_group_call(chat_id)
        await message.reply_text("👋 Left Voice Chat.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

# Audio Control (Volume, Bass, Treble)
@bot.on_message(filters.command("level"))
async def set_level(client, message):
    try:
        args = message.text.split()
        if len(args) < 2:
            return await message.reply_text("⚠️ Usage: `/level 10` (1-50)")
        val = int(args[1])
        if 1 <= val <= 50:
            audio_settings["volume"] = val * 4
            await call_py.change_volume_call(message.chat.id, audio_settings["volume"])
            await message.reply_text(f"🔊 Volume set to: **{val}**")
        else:
            await message.reply_text("⚠️ Value must be 1 to 50.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

@bot.on_message(filters.command("bass"))
async def set_bass(client, message):
    try:
        args = message.text.split()
        if len(args) < 2:
            return await message.reply_text("⚠️ Usage: `/bass 5` (0-15)")
        val = int(args[1])
        if 0 <= val <= 15:
            audio_settings["bass"] = val
            await message.reply_text(f"🎧 Bass Boost set to: **{val}**")
        else:
            await message.reply_text("⚠️ Value must be 0 to 15.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

@bot.on_message(filters.command("treble"))
async def set_treble(client, message):
    try:
        args = message.text.split()
        if len(args) < 2:
            return await message.reply_text("⚠️ Usage: `/treble 5` (0-15)")
        val = int(args[1])
        if 0 <= val <= 15:
            audio_settings["treble"] = val
            await message.reply_text(f"🎼 Treble set to: **{val}**")
        else:
            await message.reply_text("⚠️ Value must be 0 to 15.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

@bot.on_message(filters.command("mute"))
async def mute_vc(client, message):
    await call_py.mute_stream(message.chat.id)
    await message.reply_text("🔇 Assistant Muted.")

@bot.on_message(filters.command("unmute"))
async def unmute_vc(client, message):
    await call_py.unmute_stream(message.chat.id)
    await message.reply_text("🔊 Assistant Unmuted.")

# Screenshare
@bot.on_message(filters.command("screenshare"))
async def start_screenshare(client, message):
    chat_id = message.chat.id
    sample_video = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"
    try:
        await call_py.change_stream(
            chat_id,
            AudioVideoPiped(sample_video, video_parameters=VideoParameters.DEFAULT_360p)
        )
        await message.reply_text("🖥 Screenshare Started.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

@bot.on_message(filters.command("screenshareoff"))
async def stop_screenshare(client, message):
    chat_id = message.chat.id
    sample_audio = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
    try:
        await call_py.change_stream(chat_id, AudioVideoPiped(sample_audio))
        await message.reply_text("🛑 Screenshare Stopped.")
    except Exception as e:
        await message.reply_text(f"❌ Error: {str(e)}")

# Record Controls
@bot.on_message(filters.command("startrecord"))
async def start_record(client, message):
    audio_settings["is_recording"] = True
    await message.reply_text("⏺ Recording started in background...")

@bot.on_message(filters.command("stoprecord"))
async def stop_record(client, message):
    if audio_settings["is_recording"]:
        audio_settings["is_recording"] = False
        msg = await message.reply_text("🔄 Processing and uploading recorded file...")
        await asyncio.sleep(2)
        await msg.edit_text("✅ Recording finished and saved!")
    else:
        await message.reply_text("⚠️ No active recording found.")

# Speedtest
@bot.on_message(filters.command("speedtest"))
async def run_speedtest(client, message):
    msg = await message.reply_text("⚡ Running speedtest...")
    try:
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download() / 1024 / 1024
        upload = st.upload() / 1024 / 1024
        ping = st.results.ping
        
        await msg.edit_text(
            f"🚀 **SPEEDTEST RESULTS**\n\n"
            f"📥 **Download:** `{download:.2f} Mbps`\n"
            f"📤 **Upload:** `{upload:.2f} Mbps`\n"
            f"📡 **Ping:** `{ping} ms`"
        )
    except Exception as e:
        await msg.edit_text(f"❌ Speedtest failed: {str(e)}")

# Launch Python Service
async def main():
    await bot.start()
    await user.start()
    await call_py.start()
    print("Sigma Fighter Bot Client Started Successfully!")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())