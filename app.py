# Faculty Search App
# Author: Rana Fahmy

from flask import Flask, render_template, request, redirect, url_for
from bs4 import BeautifulSoup
import urllib3
import json
import os
import re


def MSCS_faculty_scrape():
  http = urllib3.PoolManager()
  MSCS_faculty_url = "https://mscs.uic.edu/people/faculty/"
  requested = http.request('GET', MSCS_faculty_url)
  B1 = BeautifulSoup(requested.data.decode('utf-8'), "html5lib")
  InfoField1 = B1.find_all('span', attrs={'class': '_name'})
  my_dict = {}

  # regex to pull things like "MWF 16:00:00-16:50:00"
  sched_pattern = re.compile(r'([MTWRF]+)\s+(\d{2}:\d{2}):\d{2}\s*[-–]\s*(\d{2}:\d{2}):\d{2}')

  for info in InfoField1:
    for info2 in info.find_all('a'):
      faculty_url = info2.get('href')
      requested = http.request('GET', faculty_url)
      B2 = BeautifulSoup(requested.data.decode('utf-8'), "html5lib")

      # defaults for this faculty member
      name = ""
      email = ""
      office_hours = ""
      teaching_schedule = []

      # get name and email from the header/side block
      for x in B2.find_all('div', attrs={'class': '_colB'}):
        if x.find('h1'):
          name = x.find('h1').get_text().strip()
        else:
          for y in x.find_all('div', attrs={'class': '_row -inline'}):
            if y.find('a'):
              text = y.find('a').get_text()
              if "@" in text:
                email = text.strip()

      # rich text sections usually contain Office hours and Teaching schedule
      rich_sections = B2.find_all('div', attrs={'class': 'u-rich-text'})

      # extract office hours: just store the whole line after "Office hours"
      for section in rich_sections:
        text = section.get_text(separator="\n").strip()
        if "Office hours" in text and not office_hours:
          lines = [line.strip() for line in text.split("\n") if line.strip()]
          for idx, line in enumerate(lines):
            if line.startswith("Office hours"):
              if idx + 1 < len(lines):
                office_hours = lines[idx + 1]   # whole line, e.g. "Monday/Wednesday 11:10 AM – 12:10 PM"
              break

      # extract teaching schedule as structured items
      for section in rich_sections:
        section_text = section.get_text()
        if "Teaching schedule" in section_text:
          for li in section.find_all('li'):
            raw = li.get_text(separator=" ").strip().replace("\n", " ")
            m = sched_pattern.search(raw)
            if m:
              days_str = m.group(1)         # e.g. "MWF"
              start_time = m.group(2)       # e.g. "16:00"
              end_time = m.group(3)         # e.g. "16:50"
              days = [d for d in days_str if d in "MTWRF"]
              teaching_schedule.append({
                "raw": raw,
                "days": days,
                "start_time": start_time,
                "end_time": end_time
              })
            else:
              # if we can't parse it, at least keep the raw text
              teaching_schedule.append({
                "raw": raw,
                "days": [],
                "start_time": "",
                "end_time": ""
              })

      # if somehow nothing got added above, fall back to your original logic
      if not teaching_schedule:
        temp = B2.find_all('div', attrs={'class': 'u-rich-text'})
        if len(temp) == 2 and temp[1].find_all('li'):
          for i in temp[1].find_all('li'):
            raw = i.get_text().strip().replace("\n", " ")
            teaching_schedule.append({
              "raw": raw,
              "days": [],
              "start_time": "",
              "end_time": ""
            })
        elif temp and temp[0].find_all('li'):
          for i in temp[0].find_all('li'):
            raw = i.get_text().strip().replace("\n", " ")
            teaching_schedule.append({
              "raw": raw,
              "days": [],
              "start_time": "",
              "end_time": ""
            })

      # only store entries that have at least a name and email
      if name and email:
        my_dict[name] = {
          "email": email,
          "office_hours": office_hours,
          "teaching_schedule": teaching_schedule
        }

  if os.path.exists('Faculty_info.json'):
    os.remove('Faculty_info.json')
  with open("Faculty_info.json", "w") as f:
    json.dump(my_dict, f)



app = Flask(__name__)


@app.route('/', methods=["GET", "POST"])
def index():
  if request.method == "GET":
    return render_template('Final.html')
  if request.method == "POST":
    if request.form['btn_identifier'] == 'email_identifier':
        input_email = request.form.get('email', '').strip()

        if not input_email:
            error_text = "No email input. Please return home and try again."
            return render_template('error.html', error_text=error_text)

        matches = []

        with open("Faculty_info.json", "r") as f:
            data = json.load(f)
            for name, info in data.items():
                email = info.get("email", "")
                if input_email.lower() in email.lower():
                    office_hours = info.get("office_hours", "Not listed")
                    matches.append({
                        "name": name,
                        "email": email,
                        "office_hours": office_hours
                    })

        if not matches:
            matches = [{
                "name": "No faculty members found with this email.",
                "email": "",
                "office_hours": ""
            }]

        return render_template('emails.html', results=matches)

    if request.form['btn_identifier'] == 'time_identifier':
      disp_time_raw = request.form.get('time', '').strip()
      am_pm = request.form.get('am_pm', '').strip()
      day_raw = request.form.get('day', '').strip().lower()

      # basic validation
      if not disp_time_raw or not day_raw or not am_pm:
        error_text = "Time, day, and AM/PM are required. Please return home and try again."
        return render_template('error.html', error_text=error_text)

      # support inputs like "5" or "5:30" by taking just the hour part
      parts = disp_time_raw.split(':')
      hour_str = parts[0]

      try:
        hour = int(hour_str)
      except ValueError:
        error_text = "Invalid time entered. Please enter a number between 1 and 12."
        return render_template('error.html', error_text=error_text)

      if hour < 1 or hour > 12:
        error_text = "Invalid time entered. Please enter a number between 1 and 12."
        return render_template('error.html', error_text=error_text)

      # map full day name to the single letter code used in schedules
      day_map = {
        "monday": "M",
        "tuesday": "T",
        "wednesday": "W",
        "thursday": "R",
        "friday": "F"
      }
      day_code = day_map.get(day_raw)
      if not day_code:
        error_text = "Invalid day selected. Please try again."
        return render_template('error.html', error_text=error_text)

      # 12 hour to 24 hour conversion for matching
      if am_pm == 'pm':
        time_24 = hour + 12 if hour != 12 else 12
      elif am_pm == 'am':
        time_24 = hour if hour != 12 else 0
      else:
        error_text = "Invalid time period. Please try again."
        return render_template('error.html', error_text=error_text)

      # we only care about the hour, so build a prefix like "17:"
      time_prefix = f"{time_24:02d}:"
      disp_time = disp_time_raw

      # collect detailed match info: name, course, time, email
      match_details = []

      with open("Faculty_info.json", "r") as f:
        data = json.load(f)
        for name, info in data.items():
          email = info.get("email", "")
          schedule_list = info.get("teaching_schedule", [])
          for sched in schedule_list:
            days = sched.get("days", [])
            start_time = sched.get("start_time", "")
            end_time = sched.get("end_time", "")
            raw = sched.get("raw", "")

            # match by day and hour prefix
            if day_code in days and start_time.startswith(time_prefix):
              # try to pull something like "MATH 180" from the raw string
              parts_raw = raw.split()
              if len(parts_raw) >= 2:
                course = parts_raw[0] + " " + parts_raw[1]
              else:
                course = raw

              match_details.append({
                "name": name,
                "email": email,
                "course": course,
                "start_time": start_time,
                "end_time": end_time,
                "raw": raw
              })

      if not match_details:
        message = "There are no classes being taught at that time. Please try again."
      else:
        message = ""

      return render_template(
        'teaching.html',
        time=disp_time,
        am_pm=am_pm,
        day=day_raw.title(),
        results=match_details,
        message=message
      )


@app.route('/more_info')
def more_info():
  return render_template('more_info.html')


if __name__ == "__main__":
    MSCS_faculty_scrape()
    app.run(host="0.0.0.0", port=81)
