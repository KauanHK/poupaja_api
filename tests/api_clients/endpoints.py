class Auth:

    LOGIN = 'auth/login'
    REGISTER = 'auth/register'


class Users:
    
    USERS = 'users/'
    USERS_FIND = f'{USERS}find/'


class BotEndpoints:
    
    AUTH_REGISTER = 'bot/auth/register'
    AUTH_LOGIN = 'bot/auth/login'
    AUTH_ME = 'bot/auth/me/'
    
    BOT_USERS = 'bot/users/'
    BOT_USERS_FIND = f'{BOT_USERS}find/'

    TRANSACTIONS = 'bot/transactions/'
    SCHEDULED_PAYMENTS = 'bot/scheduled_payments/'
