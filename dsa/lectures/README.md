# DSA 錄影字幕索引（Panopto 自動字幕 SRT）

Panopto folder：`Autumn 2026 - EE P 590 A Au 26`（`9b12e253-ce65-412c-837a-b4d500342d54`）。
抓法：見 `scripts/browser/panopto.js`（`Data.svc/GetSessions` 列 session → `GenerateSRT.ashx`）。

| 日期（上課日） | 標題 | Viewer session id | 長度 | cues |
|---|---|---|---|---|
| 2026-09-30（三） | Class 1 Recording | f8969af3-ca1a-45e7-8efb-b4d800392aba | 102 min | 831 |
| 2026-10-05（一） | Mod 1 Linked Lists/Arrays [Monday, Class 2] | bd3b6921-0aad-4a76-b295-b4db001e6e3e | 51 min | 522 |
| 2026-10-07（三） | Mod 1 Linked Lists/Arrays [Wednesday, Class 3] | 25363e26-9e97-49b6-8ec2-b4dd00232019 | 114 min | 1066 |
| 2026-10-12（一） | Mod 2 Stacks/Queues, Dynamic Arrays [Monday, Class 4] | e2809ad5-7627-46e7-bbc6-b4e2001f2e73 | 106 min | 1007 |
| 2026-10-14（三） | Mod 2 Stacks/Queues [Wed, Class 5] | 7f51bb50-2453-44a1-9592-b4e40023de6a | 113 min | 980 |
| 2026-10-19（一） | Mod 3 Trees/Traversals [Mon, Class 6] | 6e8bef14-3722-4b1d-94b4-b4e9001f6e1d | 111 min | 1091 |
| 2026-10-21（三） | Mod 3 Trees/Traversals [Wed, Class 7] | 887324e8-5bc6-4517-895d-b4eb00222511 | 129 min | 997 |
| 2026-10-26（一） | Mod 3 Trees/BST [Mon, Class 8] | a75e4b14-f311-4938-9c21-b4f00023a332 | 110 min | 1151 |
| 2026-10-28（三） | Mod 4 Trees/AVL, Big-O [Wed, Class 9] | 2a320fb9-8082-4e68-bced-b4f200240c3c | 114 min | 1059 |
| 2026-11-02（一） | Mod 4 AVL, Asymptotic Analysis [Mon, Class 10] | 5414766c-8f41-465d-9a81-b4f70039291b | 106 min | 1151 |
| 2026-11-04（三） | Heaps, Midterm Review [Wed, Class 11] | 63942a74-515a-4069-9dc0-b4f90039f2f3 | 102 min | 945 |
| 2026-11-16（一） | EEP 590A: Class Meeting（Panopto 預設標題；Module 7 Heaps，Class 12） | 67a9552d-b891-4cf3-9627-b50500303882 | 106 min | 622 |
| 2026-11-18（三） | Heaps, Hashtable Intro [Wed, Class 13] | b6779590-a8a5-4d8b-9d98-b507003b7050 | 108 min | 944 |
| 2026-11-23（一） | EEP 590A: Class Meeting（Panopto 預設標題；Module 5 Hashtables，Class 14） | a0beb1cc-fc97-40b3-b6b6-b50c00308b12 | 102 min | 1109 |
| 2026-11-30（一） | Graphs [Mon, Class 15] | 34df1ed6-9179-4f96-9de8-b51300315f01 | 103 min | 845 |
| 2026-12-02（三） | Graphs, Djikstra [Wed, Class 16] | f3e364bc-582a-4668-8ce8-b515003371b0 | 111 min | 908 |
| 2026-12-07（一） | Review [Monday, Class 17] | eb7d8853-96bd-405d-bb5e-b51a002fe6d3 | 108 min | 1024 |

- Class 1 在 Panopto 的 StartTime 是 10/02，應是上傳時間；上課日以 Canvas Module 0 與 BOOTSTRAP 為準（9/30）。
- 資料夾內另有一支 9 秒的「EEP 590A: Class Meeting」（`0c21a835-…`），是空錄影，忽略。
- Class 7 的字幕從 00:25:40 才開始（前 25 分鐘沒有語音），長度以最後一句 02:08:40 計。
- Class 10 的字幕從 00:06:44 才開始，第一句是 Panopto 插入的中文說明「該逐字稿自動產生…」；長度以最後一句 01:52:40 計。
- Class 11 的字幕從 00:03:49 才開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:46:08 計。
- Class 12（11/16）的字幕從 00:52:07 才開始（前 52 分鐘沒有字幕），第一句同樣是 Panopto 插入的中文說明；長度以錄影 Duration 6392 秒計，最後一句 01:46:26。11/9 是 midterm、11/11 Veterans Day 停課，資料夾裡 11/11 有三支 1–7 分鐘的「EEP 590A: Class Meeting」（`a03a1152-…`、`46982037-…`、`e0a2fda0-…`），字幕是空的，忽略。
- Class 13（11/18）的字幕從 00:07:27 才開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:47:52 計。錄影掛在 Canvas 的 Module 5: Hashtables 底下。
- Class 12（11/16）前 52 分鐘：Panopto 沒有字幕但有聲音。11/20 從 Panopto 的 HLS 串流（`DeliveryInfo.aspx` 的 `Streams[0].StreamUrl`）抓前 53 分鐘音訊，用 career-log 的 faster-whisper `large-v3-turbo`（`~/.career-log/speech/venv`，GPU，要把 venv 裡 `nvidia/*/bin` 加進 PATH；直接餵 16 kHz mono 的 numpy array）轉成 `2026-11-16/transcript.whisper.srt`（388 段，00:02:03–00:52:44，53 分鐘音訊跑 71 秒）。音訊檔不入 repo。
- Class 14（11/23）的字幕從 00:05:08 才開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:47:32 計。11/24 抓取時 Canvas 還沒掛這支錄影。同一次抓取另回傳 11/11 的空錄影 `e0a2fda0-…`（字幕 0 bytes），已丟棄。11/25（三）感恩節停課，老師說不錄補課影片。
- Class 15（11/30）的字幕從 00:01:10 開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:44:25 計。這天因天氣和交通改成線上上課，12/7 回教室。12/1 抓取時同時回傳 11/11 的空錄影 `e0a2fda0-…`（字幕 0 bytes），已丟棄。講義 `EE590a_Class_2026-11-30_Mon_graphs_1_representations_and_BFS_student_copy.pdf`（file 156855538）已掛在 Module 8: Graphs。
- Class 16（12/2）的字幕從 00:04:35 開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:55:46 計。Panopto 標題把 Dijkstra 拼成「Djikstra」。12/3 抓取時同時回傳 11/11 的空錄影 `e0a2fda0-…`（字幕 0 bytes），已丟棄。12/3 10:10 AM PT 查 Canvas Module 8 還沒有這堂的講義，所以沒有 `slides.txt`。
- Class 17（12/7，期末複習）的字幕從 00:06:44 開始，第一句同樣是 Panopto 插入的中文說明；長度以最後一句 01:48:19 計（錄影 Duration 6500 秒）。Panopto 上 12/7 另有四支 8–84 秒的「EEP 590A: Class Meeting」（`f56a101b-…`、`c0e720b8-…`、`10fb589e-…`、`b920516a-…`），都是空錄影；其中 `10fb589e-…`（84 秒）超過 `panopto.js` 的 60 秒門檻，會用同一個日期 key 蓋掉複習課，抓取時要把它（和 11/11 的 `e0a2fda0-…`）放進 `SKIP_IDS`。Canvas 的 Panopto 連結 id `1186d202-…` 不是 Panopto 的 delivery id。講義：Module 9 的 `EE 590a Final exam review cheat sheet.pdf`（file 157242058）→ `slides.txt`；`Review_scribbles.pdf`（file 157242705，手寫板書）→ `scribbles.txt`。
