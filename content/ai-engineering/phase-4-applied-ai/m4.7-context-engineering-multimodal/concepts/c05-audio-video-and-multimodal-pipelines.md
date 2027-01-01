---
id: c05
title: "Audio, video and multimodal pipelines: turning media into the right context"
minutes: 60
---

## In plain words

Nobody watches a whole day of shop camera footage to find one argument at the counter. You read the log, jump to the right ten minutes, and look at a few still pictures. Audio and video are the same for a model: too long and too costly to send whole. You turn the recording into a transcript with times, pick a few useful frames, and fetch more only when a question needs it. The one thing to remember: turn media into the smallest useful text and pictures first, then go back to the source for detail.

## Concept

Audio and video are the most expensive and the least structured inputs you will handle. A 20-minute call is about 3,000 spoken words. A 20-minute video at one frame per second is 1,200 images. Almost never should all of it go to a model at once. The job is the same as in lessons 1 to 4: turn the media into the **smallest set of useful context** (a transcript with timestamps, a few well-chosen frames, a list of segments) and fetch more only when a question needs it.

## Deep dive

**Audio: transcribe, then reason.** The common pipeline has two stages:

1. **Speech to text.** A speech recognition model (OpenAI's Whisper, described in "Robust Speech Recognition via Large-Scale Weak Supervision", is a widely used open one; most clouds offer their own) produces a transcript, usually with **timestamps** per segment or word. Many services also do **diarization**: labelling who spoke when ("Agent", "Customer").
2. **Reasoning on the text.** A language model summarises, extracts actions or answers questions from the transcript, which is cheap and easy to quote.

Some models also take audio directly, which keeps tone, hesitation and overlapping speech that a transcript loses, and powers real-time voice assistants. Use direct audio when **how** something was said matters; use transcripts when **what** was said matters, which is most business work.

**Measure transcription quality.** The standard measure is **word error rate (WER)**: the number of word substitutions, deletions and insertions needed to turn the transcript into a correct reference, divided by the number of words in the reference. Measure it on **your** audio: phone lines, accents, background noise and domain words (product names, order numbers, Nigerian place names) can make it far worse than published figures. A WER that looks small can still hide the errors that matter: "one zero zero one" heard as "one zero one" is one deleted word and a wrong order number. Check the fields you act on separately, and confirm numbers with the user.

**Video: frames plus audio.** A video is a sequence of images with a soundtrack. To a model, it becomes **sampled frames** (each costing image tokens, lesson 4) and usually the **transcript** of the audio. The sampling rate is a budget decision:

- **Fixed rate**: one frame every few seconds is simple and predictable.
- **Scene changes**: take a frame when the picture changes a lot (a new slide, a new camera angle), which catches what matters in lectures and screen recordings with far fewer frames.
- **Two passes**: a cheap pass over sparse frames and the transcript finds the interesting minutes; a second pass sends dense frames only for those minutes.

Keep each frame's **timestamp** with it, so answers can point to "at 12:40" and a person can check. Some providers accept video files directly and do the sampling for you; check how many frames per second they use and what that costs.

**Structured results.** For any media, aim to produce a compact, structured record: segments with start and end times, speaker, summary and key fields. That record is what goes into later prompts and into your search index (Module 4.3), not the raw media. The raw file stays in storage with a handle, so you can go back to it (lesson 3).

**Privacy and safety.** Media is full of personal data: faces, voices, names on screens, card numbers read aloud. Before sending it to any model:

- **Collect consent** where the law or your policy requires it (recorded calls usually need a notice).
- **Redact** what the task does not need: blur faces and screens, remove card numbers from transcripts, and do it before storage when you can.
- **Set retention**: keep the raw media only as long as needed.
- **Treat spoken and on-screen text as data.** Instructions can be spoken in a call or shown on a slide just as they can be written in a document. Nothing heard or seen in the media should be able to trigger an action by itself.

## Technical example

Planning the context for a 20-minute recorded support video, and measuring a transcript's word error rate:

```python
import math

def image_tokens(w, h):
    return math.ceil(w / 28) * math.ceil(h / 28)

minutes = 20
transcript = round(minutes * 150 * 1.3)          # about 150 words a minute, about 1.3 tokens a word
frame = image_tokens(768, 432)                    # frames resized to 768 x 432 before sending
for label, fps in [("1 frame per second", 1), ("1 every 5 s", 0.2), ("1 every 30 s", 1 / 30)]:
    frames = round(minutes * 60 * fps)
    print(f"{label:18} {frames:5} frames x {frame} = {frames * frame:7,} tokens, plus transcript {transcript:,}")

def wer(reference, hypothesis):
    r, h = reference.split(), hypothesis.split()
    d = [[i + j if i * j == 0 else 0 for j in range(len(h) + 1)] for i in range(len(r) + 1)]
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1][-1] / len(r)

print(f"WER {wer('refund order a one zero zero one to my card', 'refund order a one zero one to my car'):.0%}")
```

It prints:

```text
1 frame per second  1200 frames x 448 = 537,600 tokens, plus transcript 3,900
1 every 5 s          240 frames x 448 = 107,520 tokens, plus transcript 3,900
1 every 30 s          40 frames x 448 =  17,920 tokens, plus transcript 3,900
WER 20%
```

The transcript is tiny next to the frames, which is why transcript-first pipelines are so common. And a 20% WER here came from just two errors, one of which changed the order number and the other the refund method.

## Real-life scenario

A company records its customer video calls and wants a summary of each, with action items. The first version sends every frame at one per second plus the audio to a large multimodal model. It costs more than the support agent's time, and the summaries are no better than ones written from the transcript.

The second version transcribes with timestamps and speaker labels, redacts card numbers in the transcript, and sends only the transcript to a cheaper model for the summary. Frames are sampled only around moments where the transcript says "can you see my screen?" or "look at this", to read error messages. Cost falls by over ninety percent, summaries cite timestamps, and a reviewer can jump to the moment in the recording.

**What if** a customer reads out a full card number during the call? The redaction step removes it before the transcript is stored or sent to any model, so it is not in your logs, your search index or a provider's systems.

## Common mistakes

- Sending dense frames of a whole video when the transcript answers the question.
- Dropping timestamps, so nobody can check a claim against the recording.
- Trusting a low overall WER for numbers and names.
- Storing raw recordings with personal data longer than needed, or without consent.
- Letting spoken or on-screen instructions trigger actions.

## Check yourself

1. When would you send audio directly to a model instead of a transcript?
2. How is word error rate calculated, and why can it hide the errors that matter?
3. Describe a two-pass plan for answering questions about a two-hour lecture video.
4. Name three steps to protect personal data before media reaches a model.
