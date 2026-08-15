"""
=================================================================
GLOBALPOP-AI - ROUTES PACKAGE
=================================================================
"""
from flask import Blueprint

main_bp = Blueprint('main', __name__)

from . import census_routes
from . import prediction_routes

print("✅ Routes package initialized")