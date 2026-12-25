def run(bot):
    print(bot.where()); 
    try: bot.note(str(bot.where()))
    except Exception as e: print(e)
    return str(bot.where())
