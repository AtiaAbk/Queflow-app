# Kiuee Voice & Natural Language Command Guide

**Kiuee** is Queflow's built-in AI Desktop & Web Assistant. Wake Kiuee by saying **"Hey Kiuee"** in either the Streamlit browser Voice Orb or the standalone desktop daemon (`python kiuee.py`).

## Wake Phrase & Phonetic Support

Speech-to-Text engines occasionally transcribe `"Kiuee"` slightly differently depending on accent and microphone. Kiuee's phonetic & fuzzy wake-word detector automatically recognizes:

- `"Hey Kiuee"` / `"Hi Kiuee"` / `"Hello Kiuee"` / `"OK Kiuee"` / `"Oi Kiuee"`
- `"Hey Queue"` / `"Hey Cue"` / `"Hey Quee"` / `"Hey Kiui"` / `"Hey Kiwi"`
- `"Hey Queflow"` / `"Hey Cueflow"`

## Example Commands (English & Banglish)

### 1. Adding Tasks
- `"Hey Kiuee, add submit lab report tomorrow at 5pm high priority"`
- `"Hey Kiuee, remind me to attend project presentation in 45 minutes urgent"`
- `"Hey Kiuee, assignment ajke rat 9 tay add koro"`
- `"Schedule team meeting next monday at 10:30 am #work"`

### 2. Completing Tasks
- `"Hey Kiuee, mark lab report as done"`
- `"Complete task #2"`
- `"homework done koro"`

### 3. Removing / Deleting Tasks
- `"Hey Kiuee, delete assignment"`
- `"Remove task 4"`
- `"note task delete koro"`
- `"Hey Kiuee, clear all expired tasks"`
- `"Clear completed tasks"`

### 4. Snoozing & Rescheduling
- `"Hey Kiuee, snooze project report by 20 minutes"`
- `"Reschedule presentation to tomorrow at 3pm"`

### 5. Checking Pending Tasks & Briefings
- `"Hey Kiuee, what tasks are pending?"`
- `"koyta task baki ache?"`
- `"Hey Kiuee, give me my daily briefing"`

## Desktop Notification & Reminder Stages

`ReminderDaemon` monitors `tasks.db` continuously in the background and dispatches native OS notifications + spoken voice alerts at four key moments:

1. **Upcoming Lead Reminder**: Fires `reminder_minutes` before the scheduled deadline (default `15 min`).
2. **Urgent Final Call**: Fires `2 minutes` before deadline if still incomplete.
3. **Deadline Reached / Expired**: Alerts immediately if a task crosses its deadline undone.
4. **Pending Task Digest**: Periodically reminds you whenever pending tasks are waiting in your queue.
