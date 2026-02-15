import yt_dlp
import ffmpeg
from multiprocessing import Process, Manager


def main():
    playlist_url = "https://www.youtube.com/playlist?list=PLTkXYLHCCjlDytjE8Vv8ww5xAGp_m2eN3"  # 플레이리스트 URL

    # 비디오 리스트 4개 분할
    video1 = []
    video2 = []
    video3 = []
    video4 = []

    # yt-dlp 옵션
    ydl_opts = {
        "quiet": True,
        "extract_flat": True,
        "simulate": True,
    }

    # 플레이리스트에서 비디오 정보 추출
    playlist = yt_dlp.YoutubeDL(ydl_opts).extract_info(playlist_url, download=False)
    videos = playlist["entries"]

    # 비디오 리스트 4개 분할
    length = len(videos)
    video1 = videos[0 : length // 4]
    video2 = videos[length // 4 : length // 2]
    video3 = videos[length // 2 : length // 4 * 3]
    video4 = videos[length // 4 * 3 : length]

    # 파일 이름 받아올 리스트
    filenames = Manager().list()

    # Multiprocessing으로 동시 실행
    jobs = []
    jobs.append(
        Process(
            target=download_video,
            args=(
                filenames,
                video1,
            ),
        )
    )
    jobs.append(
        Process(
            target=download_video,
            args=(
                filenames,
                video2,
            ),
        )
    )
    jobs.append(
        Process(
            target=download_video,
            args=(
                filenames,
                video3,
            ),
        )
    )
    jobs.append(
        Process(
            target=download_video,
            args=(
                filenames,
                video4,
            ),
        )
    )
    for job in jobs:
        job.start()
    for job in jobs:
        job.join()

    print(filenames)
    merge_videos(filenames)


def download_video(filenames, videos):
    ydl_opts = {
        "outtmpl": "%(title)s.%(ext)s",
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for video in videos:
            # ydl.download([video['url']])
            filenames.append(ydl.prepare_filename(video).replace("NA", "webm"))


def merge_videos(filenames):
    open("concat.txt", "w").writelines([("file '%s'\n" % f) for f in filenames])
    ffmpeg.input("concat.txt", format="concat", safe=0).output(
        "output.mp4", c="copy"
    ).run()


if __name__ == "__main__":
    main()
