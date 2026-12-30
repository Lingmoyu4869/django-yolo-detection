from django.db import models

# Create your models here.

class UserInfo(models.Model):
    """用户信息表"""
    id = models.AutoField(primary_key=True)
    real_name = models.CharField(max_length=255, verbose_name='姓名')
    user_name = models.CharField(max_length=255, verbose_name='用户名')
    age = models.IntegerField(null=True, blank=True, verbose_name='年龄')
    phone = models.CharField(max_length=11, verbose_name='11位手机号')
    password = models.CharField(max_length=255, verbose_name='密码')
    face_encoding = models.TextField(null=True, blank=True, verbose_name='人脸特征编码')

    class Meta:
        db_table = 'user_info'
        verbose_name = '用户信息'
        verbose_name_plural = '用户信息'

    def __str__(self):
        return self.user_name
