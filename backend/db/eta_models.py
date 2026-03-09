from extensions import db


class ETALog(db.Model):
    __tablename__ = 'eta_logs'
    id = db.Column(db.Integer, primary_key=True)
    distance_km = db.Column(db.Float)
    carrier_speed = db.Column(db.Float)
    weight_kg = db.Column(db.Float)
    origin_city = db.Column(db.String)
    destination_city = db.Column(db.String)
    carrier = db.Column(db.String)
    weather_condition = db.Column(db.String)
    predicted_eta = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())
