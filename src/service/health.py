class HealthService:

    #Verifica se a api esta saudavel
    def health(self) -> dict:

        return {"status": True}
