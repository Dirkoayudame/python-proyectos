import {ApolloServer} from '@apollo/server';
import {startStandaloneServer} from '@apollo/server/standalone';
const typeDefs=`#graphql type Query{health:String!,projects:[String!]!}`;
const resolvers={Query:{health:()=> 'ok',projects:()=>['auth-service','billing-api','analytics-worker']}};
const server=new ApolloServer({typeDefs,resolvers});
const {url}=await startStandaloneServer(server,{listen:{port:3008}});
console.log('GraphQL running on',url);
