from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth.models import User

class LikedItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')




# 1️⃣ Key points about GenericForeignKey

# GenericForeignKey does not create a database column. It just combines two other fields:

# content_type → references the model (using ContentType)

# object_id → stores the primary key of the related object

# The field names in GenericForeignKey must match the actual fields.

# Case matters: content_type is correct; ContentType (capitalized) is wrong.
    

#  allows a model to have a dynamic relationship to any model in your project.