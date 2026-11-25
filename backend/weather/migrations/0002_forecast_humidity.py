from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('weather', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='forecast',
            name='humidity',
            field=models.IntegerField(default=0, verbose_name='相对湿度（%）'),
        ),
    ]
