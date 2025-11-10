from django.contrib import admin
from .models import Reservation,MenuItem,Category

admin.site.register(Category)
admin.site.register(MenuItem)

@admin.register(Reservation)

class ReservationAdmin(admin.ModelAdmin):
    list_display = ['fullname', 'date', 'time', 'status','payment_status','stripe_payment_intent']

    def get_readonly_fields(self, request, obj=None):
        if request.user.is_superuser:
            fields = [f.name for f in self.model._meta.fields]
            if 'status' in fields:
                fields.remove('status')
            return fields
        return []

   
