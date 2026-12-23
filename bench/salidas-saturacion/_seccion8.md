1. **The temperature is not fixed and cannot be fixed.** Claude Code's CLI does not expose it. Repeats measure the actual variability of the subject as FileX will find it, not that of a controlled parameter. **It is the most serious limitation of the instrument.** With an API key it would be fixed in one afternoon: designing §2 runs equally against the API, setting `temperature` and
   declaring it. **PENDING.**

2. **Two models, and the same family.** Haiku 4.5 and Sonnet 4.5. The result is replicated in both, which rule out that it is an artifact of a model, but **does not say any models of other families or small models**, that is a stage that FileX contemplates. **PENDING.**

3. **One domain, twelve requests.** Multimedia. The conclusions are about video and audio conversion catalogues. **PENDING** replicate it in the documentary domain (`docling-mcp`, 19 tools).

4. **The “Best tool” criterion is a trial.** `E4b` shows: my key declared
   `set_video_bitrate` and the model chose something at least as good. That’s why the report gives
   **always the two metrics** and does the sensitivity analysis §3.4. **The permissive metric — "a tool that solves the task" — is the robust one, and it is the one that sustains the verdict.**

5. **The catalogues are not perfectly matchable.** `video-audio-mcp` does not extract frames;
   `ffmpeg-mcp-lite` do not fix the bitrate of the audio track of a video **before measuring** (§2.4) that in such cases abstention is the right, which makes the disadjustment a useful measure rather than a defect, **tasks `E2d`, `E4a` and `E4c` are not comparisons of choice between equivalent catalogs**, and so they are marked.

6. **The server is a stub.** Serve the exact catalogs and record the calls, but do not run FFmpeg. That is correct to measure the **election** —that is what was asked—and it was also the only way to do it without the deadlock `video-audio-mcp`. **It's no use** to measure error recovery or actual correction of files. **PENDING.**

7. **Statistical potential.** n = 120 by cell in Haiku, 60 in Sonnet. Detects drops ~7 points from 100 %; **no** detects drops of 2–3 points. The affirmations of “no difference” are
   **«no difference was detected with this power»**, no « there is no».

8. **A harness failure, documented.** Haiku's execution died in iteration 274 of 360 with
   `FileNotFoundError: [WinError 2]` by creating the child process, with 5 concurrent threads. Relaunched 3 yarns and ended without incidences; `correr.py` is re-returnable and did not repeat any cells.
   The 360 rows are complete and none has `rc != 0`.
