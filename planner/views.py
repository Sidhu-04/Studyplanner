from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404

from django.db.models import Sum
from datetime import date, timedelta
import json
from .models import Subject, Task
from datetime import timedelta
from django.contrib import messages
from django.utils import timezone
# from calendar import monthrange
from django.db.models.functions import TruncMonth


@login_required
@login_required
def dashboard(request):

    # Admin Dashboard
    if request.user.is_staff:
        return admin_dashboard(request)

    today = date.today()
    week_start = today - timedelta(days=6)

    subjects = Subject.objects.filter(user=request.user)

    # ================= WEEKLY DATA =================
    weekly_data = (
    Task.objects.filter(
        subject__user=request.user,
        status='Completed',
        end_time__date__gte=week_start
    )
    .values('end_time__date')
    .annotate(total_seconds=Sum('total_seconds'))
)

    data_dict = {
        str(item['end_time__date']): round(item['total_seconds'] / 3600, 2)
        for item in weekly_data
    }

    labels = []
    data = []

    for i in range(7):
        day = week_start + timedelta(days=i)
        day_str = str(day)
        labels.append(day_str)
        data.append(data_dict.get(day_str, 0))

    # ================= TODAY HOURS =================
    today_hours = Task.objects.filter(
        subject__user=request.user,
        created_at__date=today
    ).aggregate(total=Sum('hours_studied'))['total'] or 0

    # ================= RECENT TASKS =================
    tasks = Task.objects.filter(
        subject__user=request.user
    ).order_by('-created_at')[:5]

    # ================= STUDY STREAK =================
    streak = 0
    for i in range(7):
        check_date = today - timedelta(days=i)
        studied = Task.objects.filter(
            subject__user=request.user,
            created_at__date=check_date,
            hours_studied__gt=0
        ).exists()

        if studied:
            streak += 1
        else:
            break

    context = {
        "subjects": subjects,
        "today_hours": today_hours,
        "labels": json.dumps(labels),
        "data": json.dumps(data),
        "today": today,
        "tasks": tasks,
        "streak": streak,
    }

    return render(request, "dashboard.html", context)
def admin_dashboard(request):
    users = User.objects.count()
    subjects = Subject.objects.count()
    tasks = Task.objects.count()

    return render(request, "admin_dashboard.html", {
        "users": users,
        "subjects": subjects,
        "tasks": tasks,
    })
    
@login_required
def add_subject(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        Subject.objects.create(
            user=request.user,
            name=name,
            description=description
        )
        return redirect("dashboard")

    return render(request, "add_subject.html")



@login_required
def add_task(request):
    subjects = Subject.objects.filter(user=request.user)

    if request.method == "POST":
        title = request.POST.get("title")
        subject_id = request.POST.get("subject")
        deadline = request.POST.get("deadline")
        priority = request.POST.get("priority")

        subject = Subject.objects.get(id=subject_id, user=request.user)

        Task.objects.create(
            subject=subject,
            title=title,
            deadline=deadline,
            priority=priority,
        )

        return redirect("dashboard")

    return render(request, "add_task.html", {"subjects": subjects})


@login_required
def edit_task(request, id):
    task = Task.objects.get(id=id, subject__user=request.user)
    subjects = Subject.objects.filter(user=request.user)

    if request.method == "POST":
        task.title = request.POST.get("title")
        task.subject_id = request.POST.get("subject")
        deadline = request.POST.get("deadline")
        if deadline:
            task.deadline = deadline
        task.priority = request.POST.get("priority")
        task.status = request.POST.get("status")
        task.hours_studied = request.POST.get("hours_studied") or 0
        task.save()

        return redirect("dashboard")

    return render(request, "edit_task.html", {
        "task": task,
        "subjects": subjects
    })


@login_required
def delete_task(request, id):
    task = Task.objects.get(id=id, subject__user=request.user)
    task.delete()
    return redirect("dashboard")
def home(request):
    return redirect('login')






@login_required
def profile(request):
    from calendar import monthrange

    today = date.today()
    month_start = today.replace(day=1)

    # ================= MONTHLY CHART =================
    total_days = monthrange(today.year, today.month)[1]
    labels = []
    data = []

    for day in range(1, total_days + 1):
        current_day = today.replace(day=day)

        total_seconds = Task.objects.filter(
            subject__user=request.user,
            status='Completed',
            end_time__date=current_day
        ).aggregate(
            Sum('total_seconds')
        )['total_seconds__sum'] or 0

        labels.append(str(day))
        data.append(total_seconds)

    # ================= LIFETIME CHART =================
    lifetime_data = (
        Task.objects.filter(
            subject__user=request.user,
            status='Completed',
            end_time__isnull=False
        )
        .annotate(month=TruncMonth('end_time'))
        .values('month')
        .annotate(total=Sum('total_seconds'))
        .order_by('month')
    )

    lifetime_labels = []
    lifetime_seconds = []

    for entry in lifetime_data:
        month_label = entry['month'].strftime("%b %Y")
        lifetime_labels.append(month_label)
        lifetime_seconds.append(entry['total'] or 0)

    return render(request, "profile.html", {
        "labels": labels,
        "data": data,
        "lifetime_labels": lifetime_labels,
        "lifetime_data": lifetime_seconds,
    })

@login_required
def edit_profile(request):
    if request.method == "POST":
        email = request.POST.get("email")
        request.user.email = email
        request.user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("profile")

    return render(request, "edit_profile.html")


def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        messages.success(request, "Account created successfully!")
        return redirect("login")

    return render(request, "register.html")







@login_required
def start_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, subject__user=request.user)

    if task.status in ["Pending", "Paused"]:
        task.status = "In Progress"
        task.start_time = timezone.now()
        task.save()

    return redirect("dashboard")



@login_required
def pause_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, subject__user=request.user)

    if task.status == "In Progress" and task.start_time:
        duration = timezone.now() - task.start_time
        task.total_seconds += int(duration.total_seconds())

        task.status = "Paused"
        task.start_time = None
        task.save()

    return redirect("dashboard")

@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, subject__user=request.user)

    if task.status in ["In Progress", "Paused"]:

        if task.start_time:
            duration = timezone.now() - task.start_time
            task.total_seconds += int(duration.total_seconds())

        task.status = "Completed"
        task.end_time = timezone.now()
        task.start_time = None
        task.save()

    return redirect("dashboard")


@login_required
def monthly_analytics(request):
    from django.db.models import Sum
    from datetime import date

    today = date.today()
    month_start = today.replace(day=1)

    monthly_tasks = Task.objects.filter(
        subject__user=request.user,
        status='Completed',
        end_time__date__gte=month_start
    )

    total_seconds = monthly_tasks.aggregate(
        Sum('total_seconds')
    )['total_seconds__sum'] or 0

    total_hours = round(total_seconds / 3600, 2)

    return render(request, "monthly.html", {
        "total_hours": total_hours,
    })