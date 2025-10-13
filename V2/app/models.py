"""
@File   : models
@Author : 74775
@Date   : 2025/8/27 17:48
"""
from enum import IntEnum

from tortoise import Model, fields

class ProductType(IntEnum):
    article = 1
    page = 2

class Status(IntEnum):
    on = 1
    off = 0

class AbstractAdmin(Model):
    username = fields.CharField(max_length=50, unique=True)
    password = fields.CharField(max_length=200)

    class Meta:
        abstract = True

"""
Both 3 class above are abstract class, which means they cannot be instantiated.
"""

class Admin(AbstractAdmin):
    email = fields.CharField(max_length=200, default="")
    avatar = fields.CharField(max_length=200, default="")
    intro = fields.TextField(default="")

    def __str__(self):
        return f"{self.pk}#{self.username}"


class Category(Model):
    slug = fields.CharField(max_length=200)
    name = fields.CharField(max_length=200)


class Product(Model):
    categories = fields.ManyToManyField("models.Category")
    name = fields.CharField(max_length=50)
    view_num = fields.IntField(description="View Num")
    sort = fields.IntField()
    is_reviewed = fields.BooleanField(description="Is Reviewed")
    type = fields.IntEnumField(ProductType, description="Product Type")
    image = fields.CharField(max_length=200)
    body = fields.TextField()


class Config(Model):
    label = fields.CharField(max_length=200)
    key = fields.CharField(max_length=20, unique=True, description="Unique key for config")
    value = fields.TextField()
    status: Status = fields.IntEnumField(Status, default=Status.on)
