"""Naudotojas (lentelė naudotojas, settings.AUTH_USER_MODEL).

Klientas, Moderatorius ir Administratorius paveldi Naudotoją (lentelės klientas, moderatorius,
administratorius; pirminis raktas id_naudotojas)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models
from django.utils import timezone
from django.utils.functional import cached_property


def _modelis(vardas):
    from django.apps import apps
    return apps.get_model("MovieWebsite", vardas)


def prideti_vaidmeni(naudotojas, modelis, **laukai):
    """Esamam naudotojui sukuria vaidmens įrašą (Klientas / Moderatorius / Administrator)
    nekuriant naujo Naudotojo įrašo (paveldėjimo lentelėje įterpiama tik vaiko eilutė)."""
    esamas = modelis.objects.filter(pk=naudotojas.pk).first()
    if esamas:
        return esamas
    objektas = modelis(user_id=naudotojas.pk, **laukai)
    for field in Naudotojas._meta.concrete_fields:
        setattr(objektas, field.attname, getattr(naudotojas, field.attname))
    objektas.save_base(raw=True)
    return modelis.objects.get(pk=naudotojas.pk)


class NaudotojasManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, username, email=None, password=None, is_staff=False,
                    is_moderator=False, **laukai):
        """Registruotas naudotojas visada yra Klientas. is_staff=True – dar ir Administratorius,
        is_moderator=True – dar ir Moderatorius."""
        if not username:
            raise ValueError("Slapyvardis privalomas")
        laukai.pop("is_superuser", None)
        Klientas = _modelis("Klientas")
        klientas = Klientas(username=Naudotojas.normalize_username(username),
                            email=self.normalize_email(email or ""), **laukai)
        klientas.set_password(password)
        klientas.save(using=self._db)
        if is_staff:
            prideti_vaidmeni(klientas, _modelis("Administratorius"))
        if is_moderator:
            prideti_vaidmeni(klientas, _modelis("Moderatorius"), kliento_irasas_id=klientas.pk)
        return Naudotojas.objects.get(pk=klientas.pk)

    def create_superuser(self, username, email=None, password=None, **laukai):
        return self.create_user(username, email, password, is_staff=True, **laukai)


class Naudotojas(AbstractBaseUser):
    """Naudotojas (lentelė naudotojas)."""
    id = models.BigAutoField(primary_key=True, db_column="id_naudotojas")
    username = models.CharField(
        max_length=150, unique=True, db_column="slapyvardis",
        validators=[UnicodeUsernameValidator()],
        help_text="Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.",
        error_messages={"unique": "A user with that username already exists."},
    )
    date_joined = models.DateField(default=timezone.localdate, db_column="paskyros_sukurimo_data")
    first_name = models.CharField(max_length=255, blank=True, db_column="vardas")
    last_name = models.CharField(max_length=255, blank=True, db_column="pavarde")
    password = models.CharField(max_length=255, db_column="slaptazodis")
    phone = models.CharField(max_length=255, blank=True, null=True, db_column="tel_numeris")
    email = models.EmailField(max_length=255, db_column="el_pastas")
    last_login = None  # schemoje nėra

    objects = NaudotojasManager()

    USERNAME_FIELD = "username"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "naudotojas"
        verbose_name = "Naudotojas"
        verbose_name_plural = "Naudotojai"

    def __str__(self):
        return self.username

    # Tas pats asmuo kaip Naudotojas, Klientas ar Moderatorius laikomas lygiu.
    def __eq__(self, other):
        if isinstance(other, Naudotojas):
            return self.pk is not None and self.pk == other.pk
        return NotImplemented

    def __hash__(self):
        return hash(self.pk)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    # --- vaidmenys ---------------------------------------------------------
    @cached_property
    def is_staff(self):
        return _modelis("Administratorius").objects.filter(pk=self.pk).exists()

    @property
    def is_superuser(self):
        return self.is_staff

    @cached_property
    def is_moderator(self):
        return _modelis("Moderatorius").objects.filter(pk=self.pk).exists()

    @property
    def is_active(self):
        """Užblokuoto kliento (PaskyrosAktyvumas = uzblokuota) prisijungti neleidžiama."""
        busena = _modelis("Klientas").objects.filter(pk=self.pk).values_list("aktyvumo_busena", flat=True).first()
        return busena != _modelis("PaskyrosAktyvumas").UZBLOKUOTA

    @property
    def klientas_obj(self):
        """Kliento įrašas (sukuriamas, jei jo dar nėra, pvz. administratoriui)."""
        return prideti_vaidmeni(self, _modelis("Klientas"))

    # --- leidimai (Django admin) -------------------------------------------
    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_perms(self, perm_list, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff
