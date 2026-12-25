import corridor as c
def run(bot):
    m=c.Memo(); m.look(bot); c.go(bot,m,40.,lane=1.48,v=.7,limit=100); c.tell(bot,m)
