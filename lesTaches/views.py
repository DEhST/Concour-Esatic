from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.conf import settings
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from io import BytesIO
from PIL import Image as PilImage
import os
import uuid
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# ==========================
#         PAGES SIMPLES
# ==========================
def index(request):
    return render(request, 'index.html')


def gett_pdf(request):
    return render(request, 'gett_pdf.html')


# ==========================
#     EXPORT PDF UTILISATEUR
# ==========================
def export_user_pdf(request):
    """Génère un PDF avec les informations de l'utilisateur connecté."""
    if not request.user.is_authenticated:
        return HttpResponse("Accès refusé", status=403)

    buffer = BytesIO()
    p = canvas.Canvas(buffer)

    # Titre et contenu du PDF
    p.setTitle("Informations Utilisateur")
    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, 800, "Informations Utilisateur")

    p.setFont("Helvetica", 12)
    p.drawString(50, 720, f"Nom d'utilisateur : {request.user.username}")
    p.drawString(50, 740, f"Email : {request.user.email}")
    p.drawString(50, 700, f"ID utilisateur : {request.user.id}")
    p.drawString(50, 680, "Merci d’utiliser notre plateforme !")

    p.showPage()
    p.save()

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="mes_infos.pdf"'
    return response


# ==========================
#   GÉNÉRATION DE REÇU PDF
# ==========================
def get_pdf(request):
    """Génère un reçu d’inscription au format PDF avec photo optionnelle."""
    if request.method != "POST":
        return HttpResponse("Méthode non autorisée", status=405)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)

    # Données du formulaire
    data = {
        "Prénom": request.POST.get("first_name", ""),
        "Nom": request.POST.get("last_name", ""),
        "Email": request.POST.get("email", ""),
        "Téléphone": request.POST.get("phone", ""),
        "Date de naissance": request.POST.get("birthdate", ""),
        "Genre": request.POST.get("gender", ""),
        "Adresse": request.POST.get("address", ""),
        "Ville": request.POST.get("city", ""),
        "Pays": request.POST.get("country", ""),
    }

    # Titre du PDF
    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, 800, "Reçu d'inscription")

    # Affichage des infos
    p.setFont("Helvetica", 12)
    y = 760
    for label, value in data.items():
        p.drawString(50, y, f"{label} : {value}")
        y -= 20

    # Ajout de la photo
    profile_photo = request.FILES.get("profile_photo")
    if profile_photo:
        try:
            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            photo_path = os.path.join(settings.MEDIA_ROOT, f"temp_{uuid.uuid4()}.jpg")

            with open(photo_path, "wb+") as destination:
                for chunk in profile_photo.chunks():
                    destination.write(chunk)

            img = PilImage.open(photo_path)
            img.verify()

            p.drawImage(photo_path, 400, 700, width=100, height=100)

            # Supprime le fichier temporaire
            if os.path.exists(photo_path):
                os.remove(photo_path)

        except Exception as e:
            print(f"Erreur lors de l'ajout de la photo : {e}")

    # Finalisation
    p.showPage()
    p.save()
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="recu_inscription.pdf"'
    return response


# ==========================
#         CONNEXION
# ==========================
def login_view(request):
    """Connexion de l’utilisateur avec AuthenticationForm."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"✅ Bienvenue, {username} !")
                return redirect('index')
            else:
                messages.error(request, "❌ Nom d’utilisateur ou mot de passe invalide.")
        else:
            messages.error(request, "❌ Formulaire de connexion invalide.")
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


# ==========================
#        INSCRIPTION
# ==========================
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages

from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Vérification des champs
        if password != confirm_password:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return redirect('login')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return redirect('login')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Cet email est déjà utilisé.")
            return redirect('login')

        # Création du compte
        user = User.objects.create_user(username=username, email=email, password=password)

        # Authentification automatique après l’inscription
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Inscription réussie ! Bienvenue 👋")
            return redirect('dashboard')

        messages.success(request, "Inscription réussie ! Vous pouvez maintenant vous connecter.")
        return redirect('login')

    return render(request, 'register.html')


def dashboard(request):
    return render(request, 'dashboard.html')



def connexion(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Connexion réussie ! Bienvenue 👋")
            return redirect("dashboard")
        else:
            messages.error(request, "Identifiants incorrects. Veuillez réessayer.")
            return render(request, "connexion.html")

    return render(request, "connexion.html")



def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect("index")
