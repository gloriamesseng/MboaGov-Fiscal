from models.tax_obligation import TaxObligation

class TaxService:
    @staticmethod
    def get_tax_obligations(db, niu: str):

        return db.query(TaxObligation).filter_by(niu=niu).all()