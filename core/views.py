from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from .forms import SignUpForm, EventForm, TRFDonationForm, NoteForm
from .models import Event, TRFDonation, Note
from .utils import role_required
from django.contrib import messages
from django.views.decorators.http import require_POST

User = get_user_model()

# ======== Role Checks ========
def is_event_manager(user):
    return user.is_authenticated and user.role in ['admin', 'president', 'secretary']

def is_admin_president_or_secretary(user):
    return user.is_authenticated and user.role in ['admin', 'president', 'secretary']

def is_secretary(user):
    return user.is_authenticated and user.role == 'secretary'

# ======== Auth Views ========
def home(request):
    return render(request, 'core/home.html')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            first_name = form.cleaned_data['first_name'].strip().lower()
            last_name = form.cleaned_data['last_name'].strip().lower()
            base_username = f"{last_name}{first_name}"
            username = base_username
            counter = 1

            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user.username = username
            user.role = form.cleaned_data['role']
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()

    return render(request, 'core/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        login_input = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=login_input, password=password)
        if not user:
            try:
                user_obj = User.objects.get(email=login_input)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

        if user:
            login(request, user)
            next_url = request.GET.get('next')
            # 🔽 Redirect based on role
            if user.role == 'secretary':
                return redirect('secretary_dashboard')
            elif user.role in ['admin', 'president']:
                return redirect('dashboard')
            else:
                return redirect('dashboard')

        return render(request, 'core/login.html', {'error': 'Invalid credentials'})

    return render(request, 'core/login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

# ======== Dashboard ========
@login_required
def dashboard_view(request):
    notes = Note.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'core/dashboard.html', {
        'user': request.user, 
        'role': request.user.role,
        'notes': notes
    })

@login_required
def select_role_view(request):
    if request.user.role:
        return redirect('dashboard')

    if request.method == 'POST':
        selected_role = request.POST.get('role')
        if selected_role:
            request.user.role = selected_role
            request.user.save()
            return redirect('dashboard')

    return render(request, 'core/select_role.html')

@login_required
@user_passes_test(is_secretary)
def secretary_dashboard(request):
    notes = Note.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'core/secretary_dashboard.html', {'notes': notes})

# ======== Notes for Secretary ========
@login_required
@user_passes_test(is_secretary)
def notes_list(request):
    notes = Note.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'core/notes_list.html', {'notes': notes})

@login_required
@user_passes_test(is_secretary)
def add_note(request):
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.created_by = request.user
            note.save()
            return redirect('secretary_dashboard')
    else:
        form = NoteForm()
    return render(request, 'core/add_note.html', {'form': form})

# ======== Finances Views ========
@login_required
def finances_view(request):
    return render(request, 'core/finances_overview.html')

@role_required(['admin', 'president', 'secretary'])
def paid_dues_view(request):
    return render(request, 'core/paid_dues.html')

@role_required(['admin', 'president', 'secretary'])
def pending_dues_view(request):
    return render(request, 'core/pending_dues.html')

@role_required(['admin', 'president', 'secretary'])
def donations_view(request):
    return render(request, 'core/donations.html')

@role_required(['admin', 'president', 'secretary'])
def trf_donations_view(request):
    return render(request, 'core/trf_donations.html')

@login_required
@user_passes_test(is_event_manager)
def update_finances(request):
    if request.method == 'POST':
        form = TRFDonationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('finances')
    else:
        form = TRFDonationForm()
    return render(request, 'core/update_finances.html', {'form': form})

# ======== Events Views ========
@login_required
@user_passes_test(is_event_manager)
def create_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('events')
    else:
        form = EventForm()
    return render(request, 'core/create_event.html', {'form': form})

@role_required(['admin', 'president', 'secretary', 'member'])
def events_view(request):
    events = Event.objects.all().order_by('-date')
    return render(request, 'core/events.html', {'events': events})

# ======== Calendar & About ========
@login_required
def calendar_view(request):
    events = Event.objects.all().order_by('date')
    return render(request, 'core/calendar.html', {'events': events})

@login_required
def about_view(request):
    return render(request, 'core/about.html')

@login_required
def user_dashboard(request):
    notes = Note.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'core/dashboard.html', {
        'user': request.user,
        'role': request.user.role,
        'notes': notes
    })

# ======== TRF Donations Management ========
@user_passes_test(is_admin_president_or_secretary)
def add_trf_donation(request):
    if request.method == 'POST':
        form = TRFDonationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('trf_donations_list')
    else:
        form = TRFDonationForm()
    return render(request, 'core/add_trf_donation.html', {'form': form})

@user_passes_test(is_admin_president_or_secretary)
def edit_trf_donation(request, pk):
    donation = get_object_or_404(TRFDonation, pk=pk)
    if request.method == 'POST':
        form = TRFDonationForm(request.POST, instance=donation)
        if form.is_valid():
            form.save()
            return redirect('trf_donations_list')
    else:
        form = TRFDonationForm(instance=donation)
    return render(request, 'core/edit_trf_donation.html', {'form': form})

@user_passes_test(is_admin_president_or_secretary)
def delete_trf_donation(request, pk):
    donation = get_object_or_404(TRFDonation, pk=pk)
    if request.method == 'POST':
        donation.delete()
        return redirect('trf_donations_list')
    return render(request, 'core/delete_trf_donation.html', {'donation': donation})

@user_passes_test(is_admin_president_or_secretary)
def trf_donations_list(request):
    donations = TRFDonation.objects.all().order_by('-date')
    return render(request, 'core/trf_donations_list.html', {'donations': donations})

# ======== Payment Processing ========
@login_required
def pay_dues(request):
    if request.method == 'POST':
        # process request.POST['amount'] and request.POST['method']
        return redirect('secretary_dashboard')
    return redirect('secretary_dashboard')

@login_required
def make_donation(request):
    if request.method == 'POST':
        # process request.POST['donor_amount'] and request.POST['donor_method']
        return redirect('secretary_dashboard')
    return redirect('secretary_dashboard')

@require_POST
def process_payment(request):
    number = request.POST.get("number")
    amount = request.POST.get("amount")
    payment_type = request.POST.get("payment_type")

    # Save or process this data — e.g. store in DB or call M-Pesa API
    messages.success(request, f"{payment_type} of KES {amount} submitted successfully.")
    return redirect("dashboard") 



@login_required
def event_list(request):
    events = Event.objects.all().order_by('-date')  # Filter as needed
    return render(request, 'core/events.html', {'events': events})


def event_page(request):
    events = Event.objects.all().order_by('-date')
    return render(request, 'core/events.html', {'events': events})



def pay_dues(request):
    if request.method == 'POST':
        method = request.POST.get('method')
        amount = request.POST.get('amount')
        # Logic to process payment goes here
        messages.success(request, "Dues paid successfully!")
        return redirect('dashboard')

def make_donation(request):
    if request.method == 'POST':
        method = request.POST.get('donor_method')
        amount = request.POST.get('donor_amount')
        # Logic to process donation goes here
        messages.success(request, "Donation successful!")
        return redirect('dashboard')


