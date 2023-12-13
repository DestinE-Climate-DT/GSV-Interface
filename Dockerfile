ARG _INSTALL_ROOT=/opt/FDB
ARG _SRC_ROOT=/opt/sources
ARG IMAGE=ghcr.io/destine-climate-dt/fdb:5.11.10-ubuntu
FROM ${IMAGE} as deps


# CDO version 2.2.2
# url does not correlate with version

ARG _INSTALL_ROOT
ARG _SRC_ROOT
ENV _TOOLS="wget gzip tar"

# In ubuntu the gcc compiler is pulled as a dependency to python3-pip
# So we don't need to install it on the ubuntu side
RUN if [ -x "$(command -v apt-get)" ]; then apt-get update -y && apt-get install -y $_TOOLS && apt-get clean; \
    elif [ -x "$(command -v zypper)" ]; then zypper -n install $_TOOLS gcc-c++ && zypper -n install -t pattern devel_basis && zypper clean --all ; \
    else echo "No valid package manager"; \
    fi
ENV PKG_CONFIG_PATH=$PKG_CONFIG_PATH:$_INSTALL_ROOT/netcdf/lib/pkgconfg
ENV LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$_INSTALL_ROOT/netcdf/lib:$_INSTALL_ROOT/netcdf/lib64
ENV LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$_INSTALL_ROOT/hdf5/lib:$_INSTALL_ROOT/hdf5/lib64
ENV LIBRARY_PATH=$LIBRARY_PATH:$_INSTALL_ROOT/netcdf/lib:$_INSTALL_ROOT/netcdf/lib64
ENV LIBRARY_PATH=$LIBRARY_PATH:$_INSTALL_ROOT/hdf5/lib:$_INSTALL_ROOT/hdf5/lib64
ENV PATH=$_INSTALL_ROOT/netcdf/bin:/$PATH
ENV CPATH=$CPATH:$_INSTALL_ROOT/netcdf/include
RUN mkdir -p $_SRC_ROOT
RUN cd $_SRC_ROOT && wget https://code.mpimet.mpg.de/attachments/download/28882/cdo-2.2.2.tar.gz && \
    tar -xvf  cdo-2.2.2.tar.gz && \
    cd cdo-2.2.2 && \
    ./configure --enable-netcdf4 --prefix=$_INSTALL_ROOT/cdo --with-netcdf=$_INSTALL_ROOT/netcdf --with-hdf5=$_INSTALL_ROOT/hdf5 &&\
    make -j 4 && make install

FROM ${IMAGE} 
ARG _INSTALL_ROOT
ARG _SRC_ROOT
ADD ./ $_SRC_ROOT/GSV/  
RUN pip3 install --upgrade pip && pip3 install setuptools==68.2.
RUN cd $_SRC_ROOT/GSV && pip3 install . 

COPY --from=deps $_INSTALL_ROOT/cdo $_INSTALL_ROOT/cdo
ENV LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$_INSTALL_ROOT/eccodes/lib:$_INSTALL_ROOT/eccodes/lib64
ENV LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$_INSTALL_ROOT/netcdf/lib:$_INSTALL_ROOT/netcdf/lib64
ENV LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$_INSTALL_ROOT/hdf5/lib:$_INSTALL_ROOT/hdf5/lib64
ENV PATH=$PATH:$_INSTALL_ROOT/cdo/bin
# Some tests fails most likely due to missing input data
# Also /opt/FDB/fdb/etc/fdb/spaces is missing, no idea what should be there.
