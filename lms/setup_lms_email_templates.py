import os

TEMPLATES_DIR = "/home/dev/frappe-bench/apps/lms/lms/templates/emails"
os.makedirs(TEMPLATES_DIR, exist_ok=True)

templates = {}

# 1. Payment Reminder (24-Hour Recovery)
templates["payment_reminder.html"] = """<!-- N06: 24-Hour Incomplete Payment Checkout Recovery Reminder -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #9a3412 0%, #c2410c 50%, #ea580c 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🛒</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Your Course Seat is Waiting!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Complete your checkout to secure your enrollment slot</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ student_name or billing_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      We noticed that you started enrolling in <strong style="color: #1e293b;">{{ course_title or title or 'Python Data Science Masterclass' }}</strong> yesterday, but your checkout was not completed.
    </p>

    <!-- Urgency Card -->
    <div style="background: #fff7ed; border-radius: 12px; border: 1px solid #ffedd5; padding: 20px 24px; margin-bottom: 24px;">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #ea580c; text-transform: uppercase; margin-bottom: 12px;">⏳ Seat Reservation Notice</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 45%;">Course</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ course_title or title or 'Python Data Science Masterclass' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fed7aa;">Tuition Fee</td>
          <td style="padding: 8px 0; color: #ea580c; font-size: 14px; font-weight: 700; border-top: 1px solid #fed7aa;">{{ amount or '₹4,999.00' }} <span style="font-size: 11px; background: #ea580c; color: #fff; padding: 2px 6px; border-radius: 4px; margin-left: 6px;">Reserved Discount</span></td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fed7aa;">Slot Reservation</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #fed7aa;">Expires in 24 Hours</td>
        </tr>
      </table>
    </div>

    <!-- Highlights -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 28px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #64748b; text-transform: uppercase; margin-bottom: 12px;">✨ Included with Your Enrollment</div>
      <ul style="margin: 0; padding-left: 20px; color: #475569; font-size: 14px; line-height: 1.8;">
        <li>Full lifetime access to 12 modules and hands-on Jupyter notebooks</li>
        <li>1-on-1 mentor code reviews & live query-solving sessions</li>
        <li>Real-world industry capstone projects for your resume portfolio</li>
        <li>Verified StrideNex LMS Completion Certificate</li>
      </ul>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ link or (site_url ~ '/lms/checkout') }}" style="display: inline-block; background: linear-gradient(135deg, #c2410c 0%, #ea580c 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(234,88,12,0.3);">
        🛒 Complete Checkout Now
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Need assistance? Reply directly to this email or reach our support team at support@stridenex.ai
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 2. Course Interest / Waitlist (Course Live & Upcoming = False)
templates["lms_course_interest.html"] = """<!-- N07/N08: Course Interest / Waitlist Live Notification -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #1e40af 0%, #2563eb 50%, #3b82f6 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🚀</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">The Course You Waited For Is Live!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Enrollment is now officially open on StrideNex LMS</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Great news! You previously registered interest in <strong style="color: #1e293b;">{{ course_title or 'Full Stack Web Development with Django & React' }}</strong>. The curriculum is finalized and enrollment is now live!
    </p>

    <!-- Details Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #2563eb; text-transform: uppercase; margin-bottom: 12px;">📚 Course Overview</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Course Title</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ course_title or 'Full Stack Web Development with Django & React' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Lead Instructor</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ instructor_name or 'Dr. Rajesh Sharma' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Format</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">Self-Paced Video Lessons + Hands-On Capstones</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ course_link or (site_url ~ '/lms/course/full-stack-web-dev') }}" style="display: inline-block; background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(37,99,235,0.3);">
        ▶ Start Learning Now
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      You received this email because you clicked 'Notify Me' on this course.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 3. Batch Enrollment Confirmation (Student)
templates["batch_confirmation.html"] = """<!-- N09: Cohort Batch Enrollment Confirmation -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #312e81 0%, #4338ca 50%, #4f46e5 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">👥</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Cohort Batch Enrolled!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Welcome to your interactive cohort learning group</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      We are delighted to confirm that you have successfully enrolled in <strong style="color: #1e293b;">{{ batch_title or 'Cloud Engineering Cohort (Oct 2026 Batch)' }}</strong>. You are now officially registered for this cohort!
    </p>

    <!-- Details Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #4f46e5; text-transform: uppercase; margin-bottom: 12px;">📋 Cohort Schedule & Details</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Batch Name</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ batch_title or 'Cloud Engineering Cohort (Oct 2026 Batch)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Start Date</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ start_date or '30 Oct 2026' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Class Timings</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ start_time or '06:30 PM' }} IST</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Medium</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ medium or 'Live Interactive Webinar + Zoom Classroom' }}</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ batch_link or (site_url ~ '/lms/batches/cloud-oct-2026') }}" style="display: inline-block; background: linear-gradient(135deg, #4338ca 0%, #4f46e5 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(79,70,229,0.3);">
        📂 Access Batch Portal
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Be sure to check your microphone and webcam before the first session.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 4. Batch Start 1-Day Reminder (Student)
templates["batch_start_reminder.html"] = """<!-- N12: Cohort Batch 1-Day Start Reminder (Student) -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #b45309 0%, #d97706 50%, #f59e0b 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">⏰</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Your Cohort Batch Starts Tomorrow!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Get ready for Day 1 of your cohort learning journey</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      This is a quick reminder that your enrolled batch <strong style="color: #1e293b;">{{ batch_title or 'Cloud Engineering Cohort (Oct 2026 Batch)' }}</strong> starts tomorrow! Please be prepared and on time for the kick-off session.
    </p>

    <!-- Schedule Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #fef3c7; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(217,119,6,0.08);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #d97706; text-transform: uppercase; margin-bottom: 12px;">🗓️ Day 1 Kickoff Details</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Batch</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ batch_title or 'Cloud Engineering Cohort (Oct 2026 Batch)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fef3c7;">Date</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #fef3c7;">{{ start_date or 'Tomorrow (30 Oct 2026)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fef3c7;">Start Time</td>
          <td style="padding: 8px 0; color: #b45309; font-size: 14px; font-weight: 700; border-top: 1px solid #fef3c7;">{{ start_time or '06:30 PM' }} IST</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fef3c7;">Instructor</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #fef3c7;">{{ instructor_name or 'Prof. Anjali Deshmukh' }}</td>
        </tr>
      </table>
    </div>

    <!-- Checklist -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 28px;">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #64748b; text-transform: uppercase; margin-bottom: 12px;">✅ Preparation Checklist</div>
      <ul style="margin: 0; padding-left: 20px; color: #475569; font-size: 14px; line-height: 1.8;">
        <li>Test your webcam, microphone, and internet connection</li>
        <li>Review and download the syllabus from the batch portal</li>
        <li>Join the cohort discussion channel to introduce yourself to peers</li>
      </ul>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ batch_link or (site_url ~ '/lms/batches/cloud-oct-2026') }}" style="display: inline-block; background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(217,119,6,0.3);">
        🚀 Open Batch Portal
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      We look forward to seeing you in class tomorrow!
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 5. Course Completion Certificate Issued (Student)
templates["certification.html"] = """<!-- N31: LMS Certificate of Completion Issued -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #15803d 0%, #16a34a 50%, #22c55e 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🎓</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Congratulations on Your Graduation!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Your official StrideNex Certificate of Completion is ready</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear <strong>{{ member_name or student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Congratulations on successfully graduating from <strong style="color: #1e293b;">{{ course_title or 'Full Stack Web Development with Django & React' }}</strong>! Your dedication, assessment results, and completed projects have earned you this accredited distinction.
    </p>

    <!-- Certificate Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 2px solid #bbf7d0; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(22,163,74,0.1);">
      <div style="text-align: center; margin-bottom: 16px;">
        <span style="background: #dcfce7; color: #15803d; font-size: 12px; font-weight: 700; padding: 4px 12px; border-radius: 20px; letter-spacing: 0.5px; text-transform: uppercase;">Verified Credential</span>
      </div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 45%;">Graduate</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ member_name or student_name or 'Abhishek Sadale' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Course Program</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ course_title or 'Full Stack Web Development with Django & React' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Credential ID</td>
          <td style="padding: 8px 0; color: #15803d; font-size: 13px; font-family: monospace; font-weight: 700; border-top: 1px solid #f1f5f9;">{{ name or 'STX-CERT-2026-8819' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Public Ledger</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 13px; border-top: 1px solid #f1f5f9;">Permanently Cryptographically Recorded</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ certificate_url or ('https://devstridenex.quantcloud.in/certificates/' ~ (name or 'STX-CERT-2026-8819')) }}" style="display: inline-block; background: linear-gradient(135deg, #16a34a 0%, #22c55e 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(22,163,74,0.3);">
        📜 View & Share Certificate
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Add this credential to your LinkedIn profile or resume to showcase your verified skill competency to recruiters.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 6. Paid Certificate Evaluation Slot Booked (Student & Evaluator CC)
templates["certificate_request_notification.html"] = """<!-- N34/N35: 1-on-1 Certificate Evaluation Slot Booked -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #4338ca 0%, #4f46e5 50%, #6366f1 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">📅</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Evaluation Slot Confirmed!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">1-on-1 technical assessment session scheduled</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hello <strong>{{ member_name or 'Abhishek Sadale' }}</strong> &amp; Evaluator <strong>{{ evaluator or 'Dr. Rajesh Sharma' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Your 1-on-1 live technical evaluation for <strong style="color: #1e293b;">{{ course or 'Advanced Backend Architecture' }}</strong> has been officially booked. Please prepare well and be on time.
    </p>

    <!-- Details Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #4f46e5; text-transform: uppercase; margin-bottom: 12px;">📋 Assessment Details</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Course</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ course or 'Advanced Backend Architecture' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Scheduled Date</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ date or 'Friday, 31 Oct 2026' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Slot Time</td>
          <td style="padding: 8px 0; color: #4338ca; font-size: 14px; font-weight: 700; border-top: 1px solid #f1f5f9;">{{ start_time or '04:00 PM' }} {{ timezone or 'IST' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Assigned Evaluator</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">{{ evaluator or 'Dr. Rajesh Sharma' }} (Lead Cloud Architect)</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ site_url or 'https://devstridenex.quantcloud.in' }}/lms/evaluations" style="display: inline-block; background: linear-gradient(135deg, #4338ca 0%, #6366f1 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(99,102,241,0.3);">
        💻 Open Evaluation Portal
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      A Google Calendar invitation with video meeting details will be sent prior to the session.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 7. Certificate Evaluation Scheduled (Calendar Meet Link)
templates["certificate_evaluation_scheduled.html"] = """<!-- N36: 1-on-1 Evaluation Meeting Scheduled & Google Meet Active -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4338ca 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">📹</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Live Evaluation Room Confirmed</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Calendar invitation & video conferencing link generated</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Your video evaluation session for <strong style="color: #1e293b;">{{ course_title or 'Advanced Backend Architecture' }}</strong> with Evaluator <strong style="color: #1e293b;">{{ evaluator_name or 'Dr. Rajesh Sharma' }}</strong> has been confirmed. The Google Meet video room is ready.
    </p>

    <!-- Meeting Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #c7d2fe; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 2px 6px rgba(67,56,202,0.08);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #4338ca; text-transform: uppercase; margin-bottom: 12px;">🗓️ Meeting Information</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Session Time</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ session_time or 'Friday, 31 Oct 2026 at 04:00 PM IST (45 Mins)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Video Link</td>
          <td style="padding: 8px 0; color: #2563eb; font-size: 14px; font-family: monospace; border-top: 1px solid #f1f5f9;">{{ meet_link or 'https://meet.google.com/stx-eval-demo' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Requirements</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; border-top: 1px solid #f1f5f9;">Working code environment ready for live demonstration</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ meet_link or 'https://meet.google.com/stx-eval-demo' }}" style="display: inline-block; background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(67,56,202,0.3);">
        📹 Join Video Evaluation Room
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      A .ics calendar file has also been synced to your primary email address.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 8. Certificate Evaluation Result (Pass / Revision)
templates["certificate_evaluation_result.html"] = """<!-- N40: Certificate Evaluation Result (Pass/Fail) -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  {% if status == "Pass" %}
  <div style="background: linear-gradient(135deg, #15803d 0%, #16a34a 50%, #22c55e 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🏆</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Evaluation Passed!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Your live technical demonstration has been approved</p>
  </div>
  {% else %}
  <div style="background: linear-gradient(135deg, #9a3412 0%, #c2410c 50%, #ea580c 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">📋</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Evaluation Feedback Available</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Evaluator notes and revision recommendations</p>
  </div>
  {% endif %}

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Your live certificate evaluation interview for <strong style="color: #1e293b;">{{ course_title or 'Advanced Backend Architecture' }}</strong> has been graded by <strong style="color: #1e293b;">{{ evaluator_name or 'Dr. Rajesh Sharma' }}</strong>.
    </p>

    <!-- Result Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #64748b; text-transform: uppercase; margin-bottom: 12px;">📊 Assessment Result</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Outcome</td>
          <td style="padding: 8px 0; font-size: 14px;">
            {% if status == "Pass" %}
            <span style="background: #dcfce7; color: #15803d; font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 20px;">✓ PASSED WITH DISTINCTION</span>
            {% else %}
            <span style="background: #fee2e2; color: #dc2626; font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 20px;">REVISION REQUIRED</span>
            {% endif %}
          </td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Score / Rating</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700; border-top: 1px solid #f1f5f9;">{{ score or '95 / 100 (Grade: A+)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Evaluator Feedback</td>
          <td style="padding: 8px 0; color: #475569; font-size: 13px; font-style: italic; line-height: 1.6; border-top: 1px solid #f1f5f9;">
            "{{ feedback or 'Demonstrated exemplary understanding of asynchronous task queuing, caching strategies with Redis, and relational database indexing. Code walkthrough was crisp and precise.' }}"
          </td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ site_url or 'https://devstridenex.quantcloud.in' }}/lms/evaluations" style="display: inline-block; background: linear-gradient(135deg, #15803d 0%, #16a34a 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(22,163,74,0.3);">
        📑 View Evaluation Report
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Your certification status has been automatically updated in your learner profile.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 9. Discussion Forum Mention
templates["mention_template.html"] = """<!-- N44: Discussion Forum Mention Notification -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #0284c7 0%, #0369a1 50%, #075985 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">💬</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">You Were Mentioned in Discussion</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">A classmate or instructor cited you in a forum thread</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ mentioned_user or 'Abhishek' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      <strong style="color: #1e293b;">{{ author_name or 'Dr. Rajesh Sharma' }}</strong> mentioned you in the forum topic:
      <strong style="color: #0284c7;">'{{ topic_title or 'Resolving Docker container port binding error' }}'</strong>.
    </p>

    <!-- Quote Box -->
    <div style="background: #ffffff; border-left: 4px solid #0284c7; border-radius: 0 12px 12px 0; padding: 18px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <p style="color: #334155; font-size: 14px; font-style: italic; line-height: 1.7; margin: 0;">
        "{{ content or '@Abhishek check your docker-compose.yml port mapping syntax on line 14 to see if 8080:80 is bound.' }}"
      </p>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ link or (site_url ~ '/lms/discussions/topic-441') }}" style="display: inline-block; background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(2,132,199,0.3);">
        💬 View and Reply to Topic
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      To change your discussion notification frequency, adjust settings in your profile.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 10. Live Class Today (Morning Reminder)
templates["live_class_reminder.html"] = """<!-- N47: Live Class Is Today (Morning Reminder) -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #991b1b 0%, #b91c1c 50%, #dc2626 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🔴</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Live Class Scheduled Today!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Interactive session &amp; architecture walkthrough</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      You have an upcoming live session today: <strong style="color: #1e293b;">{{ class_title or 'System Design - Distributed Caching with Redis' }}</strong> in cohort batch <strong style="color: #1e293b;">{{ batch_title or 'Cloud Engineering Cohort' }}</strong>.
    </p>

    <!-- Schedule Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #fecaca; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(220,38,38,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #dc2626; text-transform: uppercase; margin-bottom: 12px;">🗓️ Session Details</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Topic</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ class_title or 'System Design - Distributed Caching with Redis' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fee2e2;">Time</td>
          <td style="padding: 8px 0; color: #dc2626; font-size: 14px; font-weight: 700; border-top: 1px solid #fee2e2;">{{ time or '07:00 PM' }} IST Today</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fee2e2;">Instructor</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #fee2e2;">{{ instructor_name or 'Dr. Rajesh Sharma' }}</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ batch_link or (site_url ~ '/lms/live/redis-cache') }}" style="display: inline-block; background: linear-gradient(135deg, #b91c1c 0%, #dc2626 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(220,38,38,0.3);">
        🚀 Open Live Classroom
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      A direct 30-minute joining reminder with one-click access will be dispatched prior to class.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 11. Live Class 30-Minute Joining Link Alert
templates["live_class_30min_alert.html"] = """<!-- N49: Live Class Starting in 30 Minutes Direct Join Link -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #7f1d1d 0%, #991b1b 50%, #dc2626 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🚨</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Live Class Starts in 30 Minutes!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">The webinar classroom is now open for early entry</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hello <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Your live class <strong style="color: #1e293b;">{{ class_title or 'System Design - Distributed Caching with Redis' }}</strong> begins in exactly 30 minutes ({{ start_time or '07:00 PM IST' }}). Click below for one-click entry into the classroom.
    </p>

    <!-- Urgency Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 2px solid #f87171; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(220,38,38,0.1);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #dc2626; text-transform: uppercase; margin-bottom: 12px;">⚡ Live Room Status: Active</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Topic</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ class_title or 'System Design - Distributed Caching with Redis' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fee2e2;">Classroom Doors</td>
          <td style="padding: 8px 0; color: #16a34a; font-size: 14px; font-weight: 700; border-top: 1px solid #fee2e2;">OPEN NOW</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ join_url or (site_url ~ '/lms/live/redis-cache') }}" style="display: inline-block; background: linear-gradient(135deg, #991b1b 0%, #dc2626 100%); color: #ffffff; text-decoration: none; font-size: 16px; font-weight: 700; padding: 16px 40px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 14px rgba(220,38,38,0.4);">
        🔴 Enter Live Classroom Now
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      No password required. Your authenticated session will automatically pass through.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 12. Badge Awarded (Student)
templates["badge_awarded.html"] = """<!-- N50/N51: LMS Badge Awarded Notification -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #6b21a8 0%, #7e22ce 50%, #9333ea 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🏅</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">New Achievement Unlocked!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">You have earned a verified skill badge on StrideNex LMS</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Congratulations <strong>{{ student_name or 'Abhishek Sadale' }}</strong>!</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      You have been awarded the official <strong style="color: #7e22ce;">{{ badge_title or 'Master Algorithm Architect' }}</strong> badge! This achievement reflects your consistent technical performance.
    </p>

    <!-- Badge Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #f3e8ff; padding: 24px; margin-bottom: 24px; text-align: center; box-shadow: 0 2px 8px rgba(126,34,206,0.08);">
      <div style="display:inline-block; background: #faf5ff; border: 2px solid #d8b4fe; border-radius: 50%; width: 72px; height: 72px; line-height: 72px; font-size: 36px; margin-bottom: 12px;">🌟</div>
      <h3 style="color: #6b21a8; font-size: 18px; margin: 0 0 8px; font-weight: 700;">{{ badge_title or 'Master Algorithm Architect' }}</h3>
      <p style="color: #64748b; font-size: 13px; line-height: 1.6; margin: 0 0 16px;">
        {{ description or 'Awarded for scoring 95%+ across advanced algorithmic problem sets and database optimization challenges on the first attempt.' }}
      </p>
      <span style="background: #f3e8ff; color: #7e22ce; font-size: 12px; font-weight: 700; padding: 4px 12px; border-radius: 20px;">Added to Public Skill Ledger</span>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ profile_link or (site_url ~ '/lms/badges') }}" style="display: inline-block; background: linear-gradient(135deg, #7e22ce 0%, #9333ea 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(126,34,206,0.3);">
        🏅 View Badge Showcase
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Badges are visible to partnering tech companies looking for top talent on StrideNex Jobs.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 13. Job Application Received (Employer)
templates["job_application.html"] = """<!-- N52: Candidate Applied for Job Opportunity -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">💼</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">New Candidate Application</h1>
    <p style="color: rgba(255,255,255,0.85); font-size: 14px; margin: 0;">A verified StrideNex talent has applied for your job opening</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear Hiring Team at <strong>{{ company_name or 'TechCorp Innovations' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      A qualified student has applied for your opening: <strong style="color: #1e293b;">{{ job_title or 'Full Stack Developer' }}</strong> (Job Ref: #{{ job_id or 'JOB-2026-042' }}).
    </p>

    <!-- Candidate Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #cbd5e1; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #475569; text-transform: uppercase; margin-bottom: 12px;">👤 Candidate Profile</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Candidate Name</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ candidate_name or 'Abhishek Sadale' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Academic Standing</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">CGPA: 8.8 / 10 &bull; Computer Engineering</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Fit Score Match</td>
          <td style="padding: 8px 0; border-top: 1px solid #f1f5f9;">
            <span style="background: #dcfce7; color: #15803d; font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 20px;">92% Role Match</span>
          </td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Verified Skills</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 13px; border-top: 1px solid #f1f5f9;">Python/Django, React, Redis, Docker, System Design</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ site_url or 'https://devstridenex.quantcloud.in' }}/jobs/candidates/abhishek-sadale" style="display: inline-block; background: linear-gradient(135deg, #0f172a 0%, #334155 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(15,23,42,0.3);">
        📄 View Candidate Portfolio &amp; Resume
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Resume PDF is also attached to this notification for direct offline download.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 14. Job Report Inappropriate (Admin)
templates["job_report.html"] = """<!-- N55: Job Opportunity Reported for Review -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #7f1d1d 0%, #991b1b 50%, #b91c1c 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🚨</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Job Opportunity Reported</h1>
    <p style="color: rgba(255,255,255,0.85); font-size: 14px; margin: 0;">Administrative moderation review required</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Attention <strong>System Administrator</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      A job opportunity listing has been flagged by a platform user as potentially inappropriate or non-compliant with platform policies.
    </p>

    <!-- Report Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #fecaca; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(185,28,28,0.06);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #b91c1c; text-transform: uppercase; margin-bottom: 12px;">🛡️ Moderation Report Details</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 40%;">Job Opportunity</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ job_title or 'Senior Backend Engineer (Ref: #JOB-2026-042)' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fee2e2;">Reported Reason</td>
          <td style="padding: 8px 0; color: #b91c1c; font-size: 14px; font-weight: 600; border-top: 1px solid #fee2e2;">{{ reason or 'Suspected spam listing with suspicious external link requirement' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #fee2e2;">Report Timestamp</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; border-top: 1px solid #fee2e2;">{{ timestamp or '29 Oct 2026, 10:45 AM IST' }}</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ site_url or 'https://devstridenex.quantcloud.in' }}/desk#Form/Job%20Opportunity" style="display: inline-block; background: linear-gradient(135deg, #7f1d1d 0%, #b91c1c 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(185,28,28,0.3);">
        🛡️ Review Listing in Admin Desk
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      The listing will remain under temporary moderation hold until administrator sign-off.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 15. 75% Progress Milestone
templates["course_milestone_75.html"] = """<!-- N58: 75% Course Progress Milestone Encouragement -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #c2410c 0%, #ea580c 50%, #f97316 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🔥</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">75% Course Completed! You're on Fire</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Only a few lessons left until your verified certificate</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Great job <strong>{{ student_name or 'Abhishek' }}</strong>!</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      You have officially crossed <strong style="color: #ea580c;">75% completion</strong> in <strong style="color: #1e293b;">{{ course_title or 'Backend Cloud Engineering' }}</strong>. Your dedication and study momentum are inspiring!
    </p>

    <!-- Progress Bar Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #fed7aa; padding: 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(234,88,12,0.06);">
      <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
        <span style="font-size: 14px; font-weight: 700; color: #1e293b;">Course Completion</span>
        <span style="font-size: 14px; font-weight: 700; color: #ea580c;">75%</span>
      </div>
      <div style="background: #fed7aa; border-radius: 10px; height: 12px; overflow: hidden; margin-bottom: 16px;">
        <div style="background: linear-gradient(90deg, #ea580c, #f97316); width: 75%; height: 100%; border-radius: 10px;"></div>
      </div>
      <p style="color: #64748b; font-size: 13px; line-height: 1.6; margin: 0;">
        🎯 <strong>What's left:</strong> Complete the final microservices capstone project and pass your final evaluation quiz to graduate this week!
      </p>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ course_link or (site_url ~ '/lms/course/backend-cloud') }}" style="display: inline-block; background: linear-gradient(135deg, #c2410c 0%, #ea580c 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(234,88,12,0.3);">
        ▶ Resume Next Lesson
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Keep your streak alive — finishing courses in high velocity boosts your ranking on StrideNex Talent search.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 16. 100% Progress Milestone Celebration
templates["course_milestone_100.html"] = """<!-- N59: 100% Course Completion Milestone Celebration -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #065f46 0%, #047857 50%, #059669 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🎉</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">100% Course Completed! Celebration Time</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">You have mastered all modules and hands-on capstones</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Outstanding work <strong>{{ student_name or 'Abhishek' }}</strong>!</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      You have officially completed <strong style="color: #047857;">100% of {{ course_title or 'Backend Cloud Engineering' }}</strong>! Every lesson, code assignment, and project has been conquered.
    </p>

    <!-- Celebration Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 2px solid #a7f3d0; padding: 24px; margin-bottom: 24px; text-align: center; box-shadow: 0 2px 8px rgba(4,120,87,0.08);">
      <div style="font-size: 40px; margin-bottom: 12px;">🏆</div>
      <h3 style="color: #065f46; font-size: 18px; margin: 0 0 8px; font-weight: 700;">Curriculum Fully Mastered</h3>
      <p style="color: #64748b; font-size: 14px; line-height: 1.6; margin: 0 0 16px;">
        Your verified certificate is ready to be claimed and permanently recorded to your public skill ledger.
      </p>
      <span style="background: #d1fae5; color: #047857; font-size: 12px; font-weight: 700; padding: 4px 12px; border-radius: 20px;">Ready for Certification</span>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ certificate_link or (site_url ~ '/lms/course/backend-cloud') }}" style="display: inline-block; background: linear-gradient(135deg, #047857 0%, #059669 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(4,120,87,0.3);">
        🎓 Claim Your Verified Certificate
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Share your achievement on LinkedIn to stand out to leading tech recruiters!
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 17. Master Academic Program Completion
templates["program_completion.html"] = """<!-- N71: Master Academic Program Completion (100% Master Track) -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4338ca 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🏆</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Program Graduation Complete!</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">You have conquered all courses in this master academic track</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Dear <strong>{{ student_name or 'Abhishek Sadale' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      Congratulations on graduating from the comprehensive <strong style="color: #1e293b;">{{ program_title or 'Full Stack Cloud Architecture Master Program' }}</strong>! You have demonstrated relentless grit and deep technical competence.
    </p>

    <!-- Master Program Details Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 2px solid #c7d2fe; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(67,56,202,0.1);">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #4338ca; text-transform: uppercase; margin-bottom: 12px;">🌟 Master Credential Summary</div>
      <table style="width: 100%; border-collapse: collapse;">
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; width: 45%;">Academic Track</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 700;">{{ program_title or 'Full Stack Cloud Architecture Master Program' }}</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Curriculum Scope</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">5 Core Courses &bull; 12 Capstones Passed</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Accredited Learning</td>
          <td style="padding: 8px 0; color: #1e293b; font-size: 14px; font-weight: 600; border-top: 1px solid #f1f5f9;">120+ Verified Hours</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #64748b; font-size: 14px; border-top: 1px solid #f1f5f9;">Master Credential ID</td>
          <td style="padding: 8px 0; color: #4338ca; font-size: 13px; font-family: monospace; font-weight: 700; border-top: 1px solid #f1f5f9;">{{ credential_id or 'STX-PROG-2026-0042' }}</td>
        </tr>
      </table>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ transcript_link or (site_url ~ '/lms/programs/full-stack-cloud') }}" style="display: inline-block; background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(67,56,202,0.3);">
        📜 View Official Master Transcript
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      Your Master Program Credential is permanently shareable with top-tier hiring partners.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 18. User OTP Verification Email
templates["user_otp_verification.html"] = """<!-- N69: Authentication OTP Verification Code -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🔑</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Your LMS Sign-In Code</h1>
    <p style="color: rgba(255,255,255,0.85); font-size: 14px; margin: 0;">One-Time Passcode for secure authentication</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ user_name or 'Abhishek' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      You requested a secure login code for your StrideNex LMS account. Please enter the verification code below:
    </p>

    <!-- OTP Display Box -->
    <div style="background: #ffffff; border-radius: 12px; border: 2px dashed #94a3b8; padding: 24px; margin-bottom: 24px; text-align: center;">
      <div style="font-size: 11px; font-weight: 700; letter-spacing: 1.5px; color: #64748b; text-transform: uppercase; margin-bottom: 8px;">One-Time Passcode (OTP)</div>
      <div style="font-size: 36px; font-weight: 800; letter-spacing: 10px; color: #0f172a; font-family: monospace;">
        {{ otp or '489201' }}
      </div>
      <p style="color: #ea580c; font-size: 12px; font-weight: 600; margin: 10px 0 0;">Valid for 10 minutes &bull; Do not share with anyone</p>
    </div>

    <!-- Magic Link Button -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ magic_link or (site_url ~ '/login/magic?token=stx89201') }}" style="display: inline-block; background: linear-gradient(135deg, #0f172a 0%, #334155 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px;">
        ⚡ One-Click Instant Sign In
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      If you did not request this login code, you can safely ignore this email.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# 19. User Password Reset
templates["user_password_reset.html"] = """<!-- N70: Password Reset Request -->
<div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #ffffff;">
  <!-- Header -->
  <div style="background: linear-gradient(135deg, #1e40af 0%, #2563eb 50%, #3b82f6 100%); border-radius: 16px 16px 0 0; padding: 40px 36px 32px; text-align: center;">
    <div style="display:inline-block; background: rgba(255,255,255,0.18); border-radius: 50%; width: 64px; height: 64px; line-height: 64px; font-size: 32px; margin-bottom: 16px;">🔐</div>
    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px; letter-spacing: -0.5px;">Password Reset Request</h1>
    <p style="color: rgba(255,255,255,0.90); font-size: 14px; margin: 0;">Create a new secure password for your StrideNex LMS account</p>
  </div>

  <!-- Body -->
  <div style="background: #f8fafc; padding: 36px 36px 28px; border-left: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0;">
    <p style="color: #1e293b; font-size: 16px; margin: 0 0 20px;">Hi <strong>{{ user_name or 'Abhishek' }}</strong>,</p>
    <p style="color: #475569; font-size: 15px; line-height: 1.6; margin: 0 0 24px;">
      We received a request to reset the password associated with your StrideNex account (<strong style="color: #1e293b;">{{ user_email or 'abhisheksadale196@gmail.com' }}</strong>). Click below to choose a new password:
    </p>

    <!-- Reset Card -->
    <div style="background: #ffffff; border-radius: 12px; border: 1px solid #bfdbfe; padding: 20px 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(37,99,235,0.06);">
      <p style="color: #1e40af; font-size: 13px; font-weight: 600; margin: 0 0 8px;">🔒 Security Tip</p>
      <p style="color: #64748b; font-size: 13px; line-height: 1.6; margin: 0;">
        This reset link is valid for 24 hours and can only be used once. For security reasons, never share this link with anyone.
      </p>
    </div>

    <!-- CTA -->
    <div style="text-align: center; margin-bottom: 24px;">
      <a href="{{ reset_password_link or (site_url ~ '/update-password?key=demo-key-xyz') }}" style="display: inline-block; background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%); color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 700; padding: 14px 36px; border-radius: 10px; letter-spacing: 0.3px; box-shadow: 0 4px 12px rgba(37,99,235,0.3);">
        🔐 Set New Password
      </a>
    </div>

    <p style="color: #94a3b8; font-size: 13px; text-align: center; margin: 0;">
      If you did not request a password reset, no action is needed. Your account remains completely secure.
    </p>
  </div>

  <!-- Footer -->
  <div style="background: #0f172a; border-radius: 0 0 16px 16px; padding: 24px 36px; text-align: center;">
    <p style="color: #ffffff; font-size: 14px; font-weight: 600; margin: 0 0 4px;">StrideNex LMS</p>
    <p style="color: #94a3b8; font-size: 12px; margin: 0;">Learn &bull; Certify &bull; Build Your Career</p>
  </div>
</div>
"""

# Write all templates to disk
for filename, content in templates.items():
    file_path = os.path.join(TEMPLATES_DIR, filename)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Updated/Created template: {filename} ({len(content)} bytes)")

print("\nAll templates successfully installed!")
