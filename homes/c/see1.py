def run(bot):
    c=bot.camera("eyes",step=1); pic,pts=c["picture"],c["points"]
    bot.note(pic.shape)
    for u,v in [(328,463),(340,470),(340,520),(150,540),(482,518),(482,432),(500,420),(330,570),(250,575),(425,580),(440,440),(620,480),(920,560),(600,400),(700,430)]:
        k=pic.shape[0]/720
        bot.note(((u,v),[round(float(x),2) for x in pts[int(v*k),int(u*k)]]))
    bot.note(bot.where()); bot.note(bot.hand("left")); bot.note({k:[round(float(x),2) for x in v] for k,v in bot.joints().items()})
