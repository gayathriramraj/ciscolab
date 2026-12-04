CPU_ALERT_THRESHOLD = 80


def is_high_cpu(cpu):
    return cpu >= CPU_ALERT_THRESHOLD
