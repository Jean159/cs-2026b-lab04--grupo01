"""Simulación Monte Carlo de resiliencia ante caídas del servicio externo de DNI (RENIEC / MINSA).

Contexto CitaSalud Arequipa:
Jornada matutina de 8 horas (480 min), 5 solicitudes de reserva de cita por minuto (2400 solicitudes en total).
El servicio externo de consulta de DNI presenta un 10 % de timeouts transitorios y una caída total de 30 minutos (minutos 180 a 210).

Tácticas comparadas:
1. 'ninguna': Sin resiliencia. Falla el DNI, se rechaza la cita del paciente.
2. 'reintentos': 3 reintentos secuenciales. Tolera fallas transitorias pero satura al proveedor durante la caída.
3. 'breaker': Reintentos (3) + Circuit Breaker con estado semiabierto + Tabla Outbox diferida en PostgreSQL.
"""
import random

MINUTOS = 480
RESERVAS_POR_MIN = 5
CAIDA = (180, 210)
P_TIMEOUT_TRANSITORIO = 0.10

class ProveedorDniExterno:
    def __init__(self, rnd):
        self.rnd = rnd
        self.llamadas_en_caida = 0

    def consultar(self, minuto):
        if CAIDA[0] <= minuto < CAIDA[1]:
            self.llamadas_en_caida += 1
            return False
        return self.rnd.random() > P_TIMEOUT_TRANSITORIO

def con_reintentos(prov, m, max_intentos=3):
    return any(prov.consultar(m) for _ in range(max_intentos))

def simular(tactica, semilla=42):
    rnd = random.Random(semilla)
    prov = ProveedorDniExterno(rnd)
    exitos = 0
    perdidos = 0
    diferidos = 0
    cola_outbox = 0
    estado_breaker = "CERRADO"
    reabrir_en = 0
    fallas_consecutivas = 0

    for m in range(MINUTOS):
        if tactica == "breaker" and estado_breaker == "ABIERTO" and m >= reabrir_en:
            estado_breaker = "SEMIABIERTO"
            if prov.consultar(m):
                estado_breaker = "CERRADO"
                fallas_consecutivas = 0
                while cola_outbox > 0 and con_reintentos(prov, m):
                    cola_outbox -= 1
                    diferidos += 1
            else:
                estado_breaker = "ABIERTO"
                reabrir_en = m + 2

        for _ in range(RESERVAS_POR_MIN):
            if tactica == "ninguna":
                ok = prov.consultar(m)
                if ok: exitos += 1
                else: perdidos += 1

            elif tactica == "reintentos":
                ok = con_reintentos(prov, m)
                if ok: exitos += 1
                else: perdidos += 1

            elif tactica == "breaker":
                if estado_breaker == "ABIERTO":
                    cola_outbox += 1
                    continue

                if con_reintentos(prov, m):
                    exitos += 1
                    fallas_consecutivas = 0
                else:
                    cola_outbox += 1
                    fallas_consecutivas += 1
                    if fallas_consecutivas >= 3 or estado_breaker == "SEMIABIERTO":
                        estado_breaker = "ABIERTO"
                        reabrir_en = m + 2

    total = MINUTOS * RESERVAS_POR_MIN
    return {
        "total": total,
        "completados": exitos + diferidos,
        "perdidos": perdidos + cola_outbox,
        "diferidos": diferidos,
        "llamadas_en_caida": prov.llamadas_en_caida
    }

if __name__ == "__main__":
    print(f"Simulación de resiliencia CitaSalud ({MINUTOS * RESERVAS_POR_MIN} solicitudes en 8 horas):")
    for t in ["ninguna", "reintentos", "breaker"]:
        r = simular(t)
        pct = (r['completados'] / r['total']) * 100
        print(f"  Táctica: {t:12s} | Completados: {r['completados']:4d} ({pct:5.1f}%) | "
              f"Perdidos: {r['perdidos']:4d} | Diferidos: {r['diferidos']:4d} | "
              f"Llamadas durante caída: {r['llamadas_en_caida']:4d}")
