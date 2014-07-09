#!/bin/sh

# Installation script to ensure that every dependency is installed for this software.
# Created to support debian/ubuntu distributions

#List packet names per distribution
APPS_DEBIAN="python python-matplotlib python-numpy"

#detect OS and linux distribution
OS=`uname -s`
REV=`uname -r`
VER=``
MACH=`uname -m`

GetVersionFromFile()
{
    VERSION=`cat $1 | tr "\n" ' ' | sed s/.*VERSION.*=\ // `
}
if [ "${OS}" = "Linux" ] ; then
    KERNEL=`uname -r`
    if [ -f /etc/redhat-release ] ; then
        DIST='RedHat'
        PSUEDONAME=`cat /etc/redhat-release | sed s/.*\(// | sed s/\)//`
        REV=`cat /etc/redhat-release | sed s/.*release\ // | sed s/\ .*//`
    elif [ -f /etc/SuSE-release ] ; then
        DIST=`cat /etc/SuSE-release | tr "\n" ' '| sed s/VERSION.*//`
        REV=`cat /etc/SuSE-release | tr "\n" ' ' | sed s/.*=\ //`
    elif [ -f /etc/mandrake-release ] ; then
        DIST='Mandrake'
        PSUEDONAME=`cat /etc/mandrake-release | sed s/.*\(// | sed s/\)//`
        REV=`cat /etc/mandrake-release | sed s/.*release\ // | sed s/\ .*//`
    elif [ -f /etc/debian_version ] ; then
        DIST="Debian"
        REV="`cat /etc/debian_version`"
    fi
    if [ -f /etc/UnitedLinux-release ] ; then
        DIST="${DIST}[`cat /etc/UnitedLinux-release | tr "\n" ' ' | sed s/VERSION.*//`]"
    fi
    OSSTR="${OS} ${DIST} ${REV} (${PSUEDONAME} ${KERNEL} ${MACH})"
    echo "Detected that we are in ${OSSTR}"
else
    echo "OS ${OS} not supported"
fi

if [ "${OS}" = "Linux" ] && [ "${DIST}" == "Debian" ] ; then
    apt-get update
    apt-get install -y $APPS_DEBIAN
fi

echo "====== Installation DONE !======"
