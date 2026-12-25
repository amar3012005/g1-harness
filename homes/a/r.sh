./body run $1 | grep -v -e 'camera' -e 'where()' -e 'feel()' -e ' walk(' -e ' wait('| cut -c1-700
