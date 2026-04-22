# Generated migration for Facebook Pixel fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ecommerce', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='storesettings',
            name='facebook_pixel_debug',
            field=models.BooleanField(default=False, help_text='Enable debug mode for Facebook Pixel (for development only)', verbose_name='Facebook Pixel Debug Mode'),
        ),
        migrations.AddField(
            model_name='storesettings',
            name='facebook_pixel_enabled',
            field=models.BooleanField(default=False, help_text='Enable or disable Facebook Pixel tracking', verbose_name='Enable Facebook Pixel'),
        ),
        migrations.AddField(
            model_name='storesettings',
            name='facebook_pixel_id',
            field=models.CharField(blank=True, help_text='Enter your Facebook Pixel ID (e.g., 1234567890123456)', max_length=50, verbose_name='Facebook Pixel ID'),
        ),
    ]