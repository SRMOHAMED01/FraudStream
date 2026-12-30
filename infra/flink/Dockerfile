FROM maven:3.9.11-eclipse-temurin-17 AS build
WORKDIR /build
COPY flink-jobs/pom.xml ./pom.xml
COPY flink-jobs/src ./src
RUN --mount=type=cache,target=/root/.m2 mvn -B -DskipTests package

FROM flink:1.18.1-scala_2.12-java17
USER root
RUN mkdir -p /opt/flink/checkpoints /opt/fraudstream && chown -R flink:flink /opt/flink/checkpoints /opt/fraudstream
COPY --from=build /build/target/fraudstream-1.0.0.jar /opt/flink/usrlib/fraudstream.jar
COPY config/rules-v1.json /opt/fraudstream/rules-v1.json
USER flink
