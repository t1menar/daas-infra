FROM alpine:3.20
# В alpine 3.20 httpd вынесен в busybox-extras.
RUN apk add --no-cache busybox-extras \
 && adduser -D -u 10001 -H daas \
 && mkdir -p /srv \
 && printf 'ok' > /srv/healthz \
 && chown -R daas:daas /srv
USER daas
EXPOSE 8080
CMD ["httpd", "-f", "-p", "8080", "-h", "/srv"]
