FROM alpine:3.20
RUN adduser -D -u 10001 -H daas \
 && mkdir -p /srv \
 && printf 'ok' > /srv/healthz \
 && chown -R daas:daas /srv
USER daas
EXPOSE 9090
CMD ["httpd", "-f", "-p", "9090", "-h", "/srv"]
