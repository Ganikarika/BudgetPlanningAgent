from utils.db import db

class Saving(db.Model):
    __tablename__ = 'savings'
    
    saving_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    goal = db.Column(db.String(255), nullable=False)
    target_amount = db.Column(db.Numeric(15, 2), nullable=False)
    current_amount = db.Column(db.Numeric(15, 2), nullable=False, default=0.00)
    deadline = db.Column(db.Date, nullable=False)

    @property
    def completion_percentage(self):
        if self.target_amount <= 0:
            return 100
        percentage = (self.current_amount / self.target_amount) * 100
        return min(round(percentage, 1), 100.0)

    def __repr__(self):
        return f"<Saving Goal {self.goal}: {self.current_amount}/{self.target_amount}>"
