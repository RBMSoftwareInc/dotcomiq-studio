from extensions import db


class VariantLog(db.Model):
    __tablename__ = 'variant_logs'
    id = db.Column(db.Integer, primary_key=True)
    customer_segment = db.Column(db.String)
    time_of_day = db.Column(db.String)
    device_type = db.Column(db.String)
    gender = db.Column(db.String)
    browser = db.Column(db.String)
    platform = db.Column(db.String)
    location = db.Column(db.String)
    num_clicks = db.Column(db.Integer)
    session_time_minutes = db.Column(db.Float)
    predicted_variant = db.Column(db.String)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())
